function addProductRow() {
  let products = document.getElementById("products");

  let firstSelect = document.querySelector("select[name='product_id']");

  let options = firstSelect.innerHTML;

  let div = document.createElement("div");

  div.innerHTML = `
        <br>

        Product

        <select name="product_id">

            ${options}

        </select>

        Qty

        <input
            type="number"
            name="quantity"
            min="1"
            value="1">
    `;

  products.appendChild(div);
}
