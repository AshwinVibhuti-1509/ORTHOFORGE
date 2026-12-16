"""OF-WEB-D004/D005/D006: restricted output and actual child process regressions."""
import asyncio
from io import BytesIO
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, RectangleObject, NumberObject, FloatObject, ArrayObject, NullObject, TextStringObject
from backend.geometry import build, drawing
from backend.render import svg, pdf
from backend.verify_output import verify_svg, verify_pdf, NS
from backend import server


class OutputRC2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layout, cls.views, _ = drawing(build('OF-S04'))
        cls.svg = svg(cls.layout, cls.views, 'OF-S04', 'a'*64)
        cls.pdf = pdf(cls.layout, cls.views, 'OF-S04', 'a'*64)

    def check_svg(self, mutate):
        root = ET.fromstring(self.svg)
        mutate(root)
        with self.assertRaises(ValueError):
            verify_svg(ET.tostring(root, encoding='unicode'), self.layout, self.views)

    def check_pdf(self, mutate, accept=False):
        writer = PdfWriter(clone_from=BytesIO(self.pdf))
        mutate(writer.pages[0], writer)
        stream = BytesIO()
        writer.write(stream)
        if accept:
            verify_pdf(stream.getvalue(), self.views)
        else:
            with self.assertRaises(ValueError):
                verify_pdf(stream.getvalue(), self.views)

    def test_positive_serializer(self):
        self.assertTrue(verify_svg(self.svg, self.layout, self.views))
        self.assertEqual(verify_pdf(self.pdf, self.views)['pages'], 1)
        # Escaped model text must still work; it is not active SVG markup.
        self.assertTrue(verify_svg(svg(self.layout, self.views, 'A & <B> ಕನ್ನಡ'), self.layout, self.views))

    def test_opaque_root_overlay(self):
        self.check_svg(lambda r: ET.SubElement(r, NS+'rect', width='297', height='210', fill='black'))

    def test_stylesheet(self):
        def mutate(r):
            ET.SubElement(r, NS+'style').text = '#DrawingContent { display:none }'
        self.check_svg(mutate)
        with self.assertRaises(ValueError):
            verify_svg('<?xml-stylesheet href="hide.css"?>'+self.svg, self.layout, self.views)

    def test_replacement_overlay_same_child_count(self):
        def mutate(r):
            r.remove(r[4]); ET.SubElement(r, NS+'rect', width='297', height='210', fill='black')
        self.check_svg(mutate)

    def test_extra_and_duplicate_groups(self):
        self.check_svg(lambda r: ET.SubElement(r, NS+'g', id='extra'))
        self.check_svg(lambda r: ET.SubElement(r[3], NS+'g', id='Front-visible'))
        self.check_svg(lambda r: r[3][0].set('id', 'Top-hidden'))

    def test_reordered_page_layers(self):
        def mutate(r):
            node = r[0]; r.remove(node); r.append(node)
        self.check_svg(mutate)

    def test_nested_script_and_primitive(self):
        for selector in (lambda r: r[3][1][0], lambda r: r[2][0]):
            with self.subTest(selector=selector):
                self.check_svg(lambda r: ET.SubElement(selector(r), NS+'script'))
        self.check_svg(lambda r: ET.SubElement(r[3][1][0], NS+'line'))

    def test_unexpected_presentation_and_clip(self):
        for key, value in (('clip-path','url(#clip)'), ('transform','translate(1)'), ('style','display:none'), ('mask','url(#m)'), ('onload','alert(1)')):
            with self.subTest(key=key):
                self.check_svg(lambda r: r[3].set(key,value))
                self.check_svg(lambda r: r[2].set(key,value))
        self.check_svg(lambda r: ET.SubElement(r[3][0], NS+'clipPath'))

    def test_labels_border_and_source_inventory(self):
        self.check_svg(lambda r: r[1].set('fill','black'))
        self.check_svg(lambda r: r[4][0].set('x','0'))
        self.check_svg(lambda r: setattr(r[4][0], 'text', 'REAR VIEW'))
        self.check_svg(lambda r: setattr(r[2][1], 'text', 'wrong scale'))
        self.check_svg(lambda r: setattr(r[-1], 'text', 'wrong source label'))

    def test_unexpected_mixed_content(self):
        self.check_svg(lambda r: setattr(r[3][0], 'text', 'stray'))
        self.check_svg(lambda r: setattr(r[3][1][0], 'tail', 'stray'))

    def test_pdf_equal_cropbox(self):
        self.check_pdf(lambda p,w: setattr(p,'cropbox',RectangleObject(p.mediabox)), accept=True)

    def test_pdf_shifted_cropbox(self):
        for x,y in ((1000,0),(0,-1000),(1,0),(0,1)):
            with self.subTest(x=x,y=y):
                self.check_pdf(lambda p,w: setattr(p,'cropbox',RectangleObject([x,y,float(p.mediabox.width)+x,float(p.mediabox.height)+y])))

    def test_pdf_inverted_and_smaller_boxes(self):
        for box in ([100,100,0,0],[0,0,100,100],[0,0,0,0]):
            with self.subTest(box=box):
                self.check_pdf(lambda p,w: setattr(p,'cropbox',RectangleObject(box)))
                self.check_pdf(lambda p,w: setattr(p,'mediabox',RectangleObject(box)))

    def test_pdf_invalid_box_types(self):
        for box in (NullObject(),ArrayObject([NumberObject(0)]*3),ArrayObject([TextStringObject('0'),NumberObject(0),NumberObject(842),NumberObject(595)])):
            self.check_pdf(lambda p,w: p.__setitem__(NameObject('/CropBox'),box))

    def test_svg_malformed(self):
        with self.assertRaises(ValueError):verify_svg('<svg>',self.layout,self.views)

    def test_pdf_shifted_media_and_crop(self):
        def mutate(p,w):
            b=RectangleObject([100,100,float(p.mediabox.width)+100,float(p.mediabox.height)+100]);p.mediabox=b;p.cropbox=RectangleObject(b)
        self.check_pdf(mutate)

    def test_pdf_inherited_shifted_crop(self):
        def mutate(p,w):
            parent=p['/Parent'];parent[NameObject('/CropBox')]=RectangleObject([1,0,float(p.mediabox.width)+1,float(p.mediabox.height)]);p.pop('/CropBox',None)
        self.check_pdf(mutate)

    def test_pdf_rotation_and_unit(self):
        self.check_pdf(lambda p,w: p.__setitem__(NameObject('/Rotate'),NumberObject(90)))
        self.check_pdf(lambda p,w: p.__setitem__(NameObject('/UserUnit'),FloatObject(2)))
        self.check_pdf(lambda p,w: p.__setitem__(NameObject('/Rotate'),FloatObject(.5)))

    def test_pdf_valid_inherited_page_boxes(self):
        def mutate(p,w):
            parent=p['/Parent'];parent[NameObject('/MediaBox')]=RectangleObject(p.mediabox);parent[NameObject('/CropBox')]=RectangleObject(p.mediabox);p.pop('/MediaBox');p.pop('/CropBox',None)
        self.check_pdf(mutate,accept=True)


class ChildCleanupRC2(unittest.TestCase):
    def test_actual_process_reaped_after_exit_timeout_and_cancel(self):
        async def run():
            with tempfile.TemporaryDirectory() as d:
                p=Path(d); children=[]; real=asyncio.create_subprocess_exec
                async def capture(*args,**kwargs):
                    child=await real(*args,**kwargs);children.append(child);return child
                def command(code):return [sys.executable,'-I','-S','-c',code]
                with patch.object(server.asyncio,'create_subprocess_exec',capture):
                    code,tail=await server.run_worker(command('import sys; print("test stderr",file=sys.stderr);sys.exit(7)'),cwd=p,env=os.environ.copy(),deadline=10,log_path=p/'exit.log')
                    self.assertEqual(code,7);self.assertIn('test stderr',tail);self.assertEqual(children[-1].returncode,7)
                    with self.assertRaises(TimeoutError):
                        await server.run_worker(command('import time;time.sleep(60)'),cwd=p,env=os.environ.copy(),deadline=.1,log_path=p/'timeout.log')
                    self.assertIsNotNone(children[-1].returncode)
                    ready=p/'ready';task=asyncio.create_task(server.run_worker(command(f'import time;open({str(ready)!r},"w").close();time.sleep(60)'),cwd=p,env=os.environ.copy(),deadline=20,log_path=p/'cancel.log'))
                    try:
                        async with asyncio.timeout(10):
                            while not ready.exists():await asyncio.sleep(.02)
                    finally:
                        task.cancel()
                        with self.assertRaises(asyncio.CancelledError):await task
                    self.assertIsNotNone(children[-1].returncode)
                    self.assertEqual(len(children),3)
        asyncio.run(run())
