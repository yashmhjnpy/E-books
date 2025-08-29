function changeQuantity(amount) {
  let qty = document.getElementById('quantity');
  let current = parseInt(qty.value);
  let newVal = current + amount;
  if (newVal >= 1) {
    qty.value = newVal;
    // You can update total price here dynamically if needed
  }
}
