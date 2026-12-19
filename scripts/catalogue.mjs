export const matches = (card,purpose,coverage) => (purpose==='all'||card.purpose===purpose)&&(coverage==='all'||card.coverage===coverage);
if(typeof document!=='undefined'){
 const cards=[...document.querySelectorAll('[data-dataset][data-purpose]')];
 const purpose=document.getElementById('purpose'),coverage=document.getElementById('coverage');
 const tools=document.getElementById('catalogue-tools'),status=document.getElementById('catalogue-status'),more=document.getElementById('more-datasets');
 function update(){let n=0,other=0;for(const card of cards){const match=matches(card.dataset,purpose.value,coverage.value);card.hidden=!match;if(match){n++;if(card.classList.contains('card'))other++;}}more.hidden=other===0;status.textContent=n?`${n} of ${cards.length} collections`:'No matching collections. Change the filters to see more.';}
 purpose.addEventListener('change',update);coverage.addEventListener('change',update);tools.hidden=false;status.hidden=false;update();
}
