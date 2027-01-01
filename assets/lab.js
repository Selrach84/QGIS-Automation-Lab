const menu = document.querySelector('.menu');
function showMenu(open) {
  menu.setAttribute('aria-expanded', open);
  document.querySelector('header').classList.toggle('expanded', open);
  if (open) document.querySelector('#navigation a').focus();
}
menu.addEventListener('click', () => showMenu(menu.getAttribute('aria-expanded') !== 'true'));
document.addEventListener('click', e => {
  if (!menu.contains(e.target)) showMenu(false);
});
document.querySelector('header').addEventListener('focusout', e => {
  if (e.relatedTarget && !e.currentTarget.contains(e.relatedTarget)) showMenu(false);
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    showMenu(false);
    menu.focus();
  }
});

function switchView(group, update) {
  const buttons = [...group.querySelectorAll('button')];
  buttons.forEach((button, index) => button.addEventListener('click', () => {
    buttons.forEach(item => item.setAttribute('aria-pressed', item === button));
    update(index);
  }));
}
function enableMap(map) {
  map.querySelectorAll('.crossings circle').forEach((point,i) => {
    point.style.setProperty('--order',i);
  });
  const selector = map.querySelector('select');
  const lots = map.querySelector('.lots');
  const pin = map.querySelector('.pin');
  const output = map.querySelector('output');
  const [prev, next] = map.querySelectorAll('.inspect button');
  function inspect() {
    const lot = document.getElementById(selector.value);
    lots.querySelector('.selected')?.classList.remove('selected');
    lot.classList.add('selected');
    const {x,y,width,height} = lot.getBBox();
    const cx = x + width/2, cy = y + height/2;
    pin.setAttribute('cx',cx);
    pin.setAttribute('cy',cy);
    map.querySelector('.leader').setAttribute('d',`M${cx} ${cy} L720 526 H800`);
    const {area, safety, type} = lot.dataset;
    const id = document.createElement('span');
    id.className = 'visually-hidden';
    id.textContent = lot.id + ' · ';
    const value = map.classList.contains('raw') ? type :
      +area ? Number(area).toLocaleString('en-US') + ' m² easement' :
      +safety ? Number(safety).toLocaleString('en-US') + ' m² safety only' : 'Unaffected';
    output.replaceChildren(id, value);
  }
  lots.addEventListener('click', event => {
    if (event.target.tagName !== 'polygon') return;
    selector.value = event.target.id;
    inspect();
  });
  selector.addEventListener('change', inspect);
  [prev,next].forEach((button,i) => button.addEventListener('click', () => {
    const count = selector.length;
    selector.selectedIndex = (selector.selectedIndex + (i ? 1 : -1) + count) % count;
    inspect();
  }));
  switchView(map.querySelector('.switch'), index => {
    map.classList.toggle('raw',index === 0);
    inspect();
  });
  selector.value = 'COR-043';
  inspect();
}
const atlas = document.querySelector('.atlas');
if (atlas) enableMap(atlas);
document.querySelectorAll('.proof').forEach(proof => {
  const views = proof.querySelectorAll('a,video');
  const video = proof.querySelector('video');
  switchView(proof.querySelector('.switch'), index => {
    views.forEach((view,i) => view.hidden = i !== index);
    if (index !== 2) video.pause();
  });
  const study = proof.closest('details');
  study.addEventListener('toggle', () => {
    if (!study.open) video.pause();
  });
});
function reveal(id) {
  const study = document.getElementById(id.slice(1));
  if (study?.matches('.case')) {
    study.open = true;
    study.scrollIntoView();
  }
}
window.addEventListener('hashchange', () => reveal(location.hash));
document.querySelectorAll('a[href^="#"]').forEach(a => a.addEventListener('click', () => reveal(a.hash)));
reveal(location.hash);
document.documentElement.classList.add('enhanced');
