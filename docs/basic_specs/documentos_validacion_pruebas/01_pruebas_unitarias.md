# Tests unitarios

## Descripción
Los tests unitarios validan que cada unidad de código, como una función o clase, funciona correctamente de manera aislada.

## Ejemplo

### Caso de prueba: cálculo de precio con descuento
```javascript
function calcularTotal(precio, descuento) {
  return precio - (precio * descuento) / 100;
}
```

### Test unitario
```javascript
describe('calcularTotal', () => {
  it('debe aplicar un descuento correctamente', () => {
    expect(calcularTotal(100, 10)).toBe(90);
  });

  it('debe mantener el precio sin descuento cuando el descuento es 0', () => {
    expect(calcularTotal(100, 0)).toBe(100);
  });
});
```

## Objetivo
Verificar la lógica de negocio individual sin depender de otros componentes.
