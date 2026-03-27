document.addEventListener("DOMContentLoaded", () => {
  const form = document.querySelector("[data-quote-form]");
  if (!form) return;

  const addButton = form.querySelector("[data-add-item]");
  const list = form.querySelector("[data-item-list]");

  addButton.addEventListener("click", () => {
    const row = document.createElement("div");
    row.className = "item-row";
    row.innerHTML = `
      <input type="text" name="item_description" placeholder="Descrição do item" />
      <input type="number" step="0.01" name="item_quantity" value="1" placeholder="Qtd." />
      <input type="text" name="item_unit" value="un" placeholder="Un." />
      <input type="text" name="item_unit_price" value="0,00" placeholder="Valor unitário" />
      <input type="text" name="item_discount" value="0,00" placeholder="Desconto" />
    `;
    list.appendChild(row);
  });
});
