// Presentation-only state and sizing. No CAD settings or generated output are owned here.
export const DESKTOP_WIDTH=1000, DESKTOP_HEIGHT=600;
export function desktopBound(w,h){return w>=DESKTOP_WIDTH&&h>=DESKTOP_HEIGHT;}
export function splitBounds(width,min=260,divider=18){
  if(!Number.isFinite(width)||width<=divider)return [0.5,0.5];
  const low=Math.min(.5,min/width), high=Math.max(low,1-(min+divider)/width);
  return [Math.min(low,high),high];
}
export function clampSplit(ratio,width){const [lo,hi]=splitBounds(width);return Math.max(lo,Math.min(hi,Number.isFinite(ratio)?ratio:.46));}
export function fitSheet(width,height,ratio,zoom=1){
  if(![width,height,ratio,zoom].every(Number.isFinite)||Math.min(width,height,ratio,zoom)<=0)return null;
  const w=Math.min(width,height*ratio)*zoom;return {width:w,height:w/ratio};
}
export function viewportSizing(width,height,dpr=1){
  if(![width,height,dpr].every(Number.isFinite)||width<=0||height<=0||dpr<=0)return null;
  const density=Math.min(dpr,2),short=Math.min(width,height);
  return {pixelWidth:Math.max(1,Math.round(width*density)),pixelHeight:Math.max(1,Math.round(height*density)),scaleX:short/width,scaleY:short/height};
}
export function tabIndex(index,key,count){if(count<1)return -1;switch(key){case 'ArrowRight':case 'ArrowDown':return (index+1)%count;case 'ArrowLeft':case 'ArrowUp':return (index+count-1)%count;case 'Home':return 0;case 'End':return count-1;default:return index;}}
export class WorkstationState{
  constructor(){this.collapsed=false;this.compact=false;this.focus=false;this.mode='split';this.ratio=.46;}
  toggleNav(){if(this.focus){this.focus=false;this.collapsed=false;}else this.collapsed=!this.collapsed;}
  toggleCompact(){this.compact=!this.compact;}
  toggleFocus(){this.focus=!this.focus;}
  maximize(mode){if(!['mesh','drawing'].includes(mode))throw Error('Invalid viewport');this.mode=this.mode===mode?'split':mode;}
  restore(){this.mode='split';}
  resize(ratio,width){this.ratio=clampSplit(ratio,width);}
}
const $=id=>document.getElementById(id);
// Reuse existing DOM nodes: tab navigation must not reset input, animation, or generation state.
export function bindTabs(list,panels,selected=0){
  const buttons=panels.map(panel=>{const b=document.createElement('button');b.type='button';b.textContent=panel.dataset.tabLabel;b.id=panel.id+'Tab';b.setAttribute('role','tab');b.setAttribute('aria-controls',panel.id);panel.setAttribute('role','tabpanel');panel.setAttribute('aria-labelledby',b.id);panel.tabIndex=0;return b;});
  list.replaceChildren(...buttons);
  function select(i,focus=false){if(i<0||i>=panels.length)return;selected=i;for(let j=0;j<panels.length;j++){const active=j===i;panels[j].hidden=!active;buttons[j].setAttribute('aria-selected',String(active));buttons[j].tabIndex=active?0:-1;}if(focus)buttons[i].focus();}
  buttons.forEach((b,i)=>{b.onclick=()=>select(i);b.onkeydown=e=>{if(!['ArrowRight','ArrowLeft','ArrowUp','ArrowDown','Home','End'].includes(e.key))return;e.preventDefault();select(tabIndex(i,e.key,buttons.length),true);};});select(selected);return {selected:()=>selected,select};
}
export function setupWorkstation(){
  const s=new WorkstationState(),split=$('studioSplit'),handle=$('splitHandle');let dragging=false;
  function geometry(){const w=split.clientWidth;if(!w)return;const ratio=clampSplit(s.ratio,w);split.style.setProperty('--left-share',`${ratio*100}%`);const [min,max]=splitBounds(w);handle.setAttribute('aria-valuemin',String(Math.round(min*100)));handle.setAttribute('aria-valuemax',String(Math.round(max*100)));handle.setAttribute('aria-valuenow',String(Math.round(ratio*100)));handle.setAttribute('aria-valuetext',`${Math.round(ratio*100)} percent model panel`);}
  function apply(){document.body.classList.toggle('nav-collapsed',s.collapsed);document.body.classList.toggle('compact',s.compact);document.body.classList.toggle('focus-mode',s.focus);$('navToggle').setAttribute('aria-expanded',String(!s.collapsed&&!s.focus));$('navToggle').title=s.focus?'Exit focus and expand navigation':s.collapsed?'Expand navigation':'Collapse navigation';$('compactToggle').setAttribute('aria-pressed',String(s.compact));$('focusToggle').setAttribute('aria-pressed',String(s.focus));split.dataset.mode=s.mode;$('restoreSplit').hidden=s.mode==='split';for(const [id,mode] of [['maximizeMesh','mesh'],['maximizeDrawing','drawing']]){const b=$(id);b.setAttribute('aria-pressed',String(s.mode===mode));b.textContent=s.mode===mode?'Restore':'Expand';}geometry();}
  $('navToggle').onclick=()=>{s.toggleNav();apply();};$('compactToggle').onclick=()=>{s.toggleCompact();apply();};$('focusToggle').onclick=()=>{s.toggleFocus();apply();};$('maximizeMesh').onclick=()=>{s.maximize('mesh');apply();};$('maximizeDrawing').onclick=()=>{s.maximize('drawing');apply();};$('restoreSplit').onclick=()=>{s.restore();apply();};
  function position(x){const b=split.getBoundingClientRect();if(b.width){s.resize((x-b.left)/b.width,b.width);geometry();}}
  handle.addEventListener('pointerdown',e=>{if(e.button!==0)return;dragging=true;handle.setPointerCapture(e.pointerId);position(e.clientX);});handle.addEventListener('pointermove',e=>{if(dragging)position(e.clientX);});for(const name of ['pointerup','pointercancel','lostpointercapture'])handle.addEventListener(name,()=>dragging=false);
  handle.addEventListener('keydown',e=>{if(!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;e.preventDefault();const w=split.clientWidth,[lo,hi]=splitBounds(w),r=clampSplit(s.ratio,w);s.resize(e.key==='Home'?lo:e.key==='End'?hi:r+(e.key==='ArrowLeft'?-.03:.03),w);geometry();});
  new ResizeObserver(geometry).observe(split);bindTabs($('labTabs'),[...$('labTabBody').children]);apply();return s;
}
// Fit is a screen-space operation. Natural dimensions are supplied explicitly for focused SVGs.
export function bindPaper(container,img,getZoom,getRatio){
  function fit(){if(img.hidden||!container.clientWidth||!container.clientHeight)return;const style=getComputedStyle(container),w=container.clientWidth-parseFloat(style.paddingLeft)-parseFloat(style.paddingRight),h=container.clientHeight-parseFloat(style.paddingTop)-parseFloat(style.paddingBottom);const box=fitSheet(w,h,getRatio(),getZoom());if(box){img.style.width=`${box.width}px`;img.style.height=`${box.height}px`;}}
  // Coalesce size notifications and image loads. No observer updates canvas/export geometry.
  let pending=0;function schedule(){if(!pending)pending=requestAnimationFrame(()=>{pending=0;fit();});}new ResizeObserver(schedule).observe(container);img.addEventListener('load',schedule);return schedule;
}
