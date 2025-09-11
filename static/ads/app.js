// ads app JS - ticket search, copy, change status, intervention form dynamics
console.log('ads app loaded');

document.addEventListener('DOMContentLoaded', function(){
  // Ticket search
  const ticketSearch = document.getElementById('ticketSearch');
  if(ticketSearch){
    ticketSearch.addEventListener('input', function(){
      const q = this.value.toLowerCase();
      document.querySelectorAll('#ticketsTable tbody tr').forEach(r=>{
        r.style.display = r.innerText.toLowerCase().includes(q) ? '' : 'none';
      });
    });
  }

  // Copy ticket id
  document.querySelectorAll('.btn-copy-code').forEach(btn=>{
    btn.addEventListener('click', async ()=>{
      const code = btn.getAttribute('data-code');
      try{ await navigator.clipboard.writeText(code); btn.innerText='Copié'; setTimeout(()=>btn.innerText='Copier #',1200);}catch(e){alert('Impossible de copier');}
    });
  });

  // Change status (admin)
  document.querySelectorAll('.btn-change-status').forEach(btn=>{
    btn.addEventListener('click', async ()=>{
      const id = btn.getAttribute('data-id');
      const newStatus = prompt('Nouveau statut (open, in_progress, done)', 'in_progress');
      if(!newStatus) return;
      const token = prompt('Entrez votre api_token (pour test)');
      if(!token) return alert('Token requis');
      try{
        const res = await fetch(`/api/tickets/${id}/status`, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({api_token: token, status: newStatus})});
        if(res.ok){ alert('Statut mis à jour'); location.reload(); } else { const data=await res.json(); alert('Erreur: '+(data.detail||res.status)); }
      }catch(e){ alert('Erreur réseau'); }
    });
  });

  // Intervention form: dynamic rows & totals
  const designationsTable = document.getElementById('designationsTable');
  const addRowBtn = document.getElementById('addRow');
  const quoteTotalEl = document.getElementById('quoteTotal');

  if(designationsTable){
    const tbody = designationsTable.querySelector('tbody');

    function attachRowListeners(tr){
      const price = tr.querySelector('.designation-pu');
      const qty = tr.querySelector('.designation-qty');
      const remove = tr.querySelector('.btn-remove');
      function recalc(){
        const p = parseFloat(price.value||0) || 0;
        const q = parseInt(qty.value||0) || 0;
        const totalTd = tr.querySelector('.designation-total');
        if(totalTd) totalTd.innerText = (p*q).toFixed(2);
        recalcQuoteTotal();
      }
      if(price) price.addEventListener('input', recalc);
      if(qty) qty.addEventListener('input', recalc);
      if(remove) remove.addEventListener('click', ()=>{ tr.remove(); recalcQuoteTotal(); });
    }

    function recalcQuoteTotal(){
      let total = 0;
      tbody.querySelectorAll('.designation-total').forEach(td=>{ total += parseFloat(td.innerText||0) || 0; });
      if(quoteTotalEl) quoteTotalEl.innerText = total.toFixed(2);
    }

    function createRow(name='', pu='', qty=''){
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td><input name="designation_name" class="form-control designation-name" value="${name}"></td>
        <td><input name="designation_unit_price" class="form-control designation-pu" type="number" step="0.01" value="${pu}"></td>
        <td><input name="designation_quantity" class="form-control designation-qty" type="number" value="${qty}"></td>
        <td class="designation-total">0.00</td>
        <td><button type="button" class="btn btn-sm btn-danger btn-remove">Suppr</button></td>
      `;
      tbody.appendChild(tr);
      attachRowListeners(tr);
      recalcQuoteTotal();
      return tr;
    }

    // attach existing rows
    tbody.querySelectorAll('tr').forEach(attachRowListeners);
    if(addRowBtn) addRowBtn.addEventListener('click', ()=> createRow());
  }

});
