# Tests E2E

## Descripción
Los tests E2E (End-to-End) validan el flujo completo del sistema desde la perspectiva del usuario final.

## Ejemplo de escenario
Un paciente inicia sesión, reserva una cita y recibe la confirmación.

## Flujo del test
```javascript
it('el paciente puede reservar una cita', async () => {
  await page.goto('http://localhost:3000/login');
  await page.fill('#email', 'paciente@correo.com');
  await page.fill('#password', '123456');
  await page.click('button[type="submit"]');

  await page.click('text=Reservar cita');
  await page.selectOption('#profesional', '2');
  await page.selectOption('#fecha', '2026-12-10');
  await page.click('text=Confirmar');

  await expect(page.locator('text=Cita confirmada')).toBeVisible();
});
```

## Objetivo
Validar que el sistema funciona como se espera en un entorno realista.
