# Tests de integración

## Descripción
Los tests de integración validan que varios componentes interactúan correctamente entre sí.

## Ejemplo de escenario
Se prueba que el servicio de reservas se conecta con la base de datos y guarda una cita correctamente.

### Flujo
1. Se crea una cita con un paciente y un profesional.
2. Se llama al servicio de reservas.
3. El servicio guarda la cita en la base de datos.
4. Se verifica que la cita queda registrada con el estado correcto.

## Ejemplo de prueba
```javascript
it('debe guardar una cita en la base de datos', async () => {
  const resultado = await servicioReservas.crearCita({
    idPaciente: 1,
    idProfesional: 2,
    fecha: '2026-12-10',
    hora: '10:30'
  });

  expect(resultado.exito).toBe(true);
  expect(resultado.cita.estado).toBe('programada');
});
```

## Objetivo
Comprobar que los módulos funcionan juntos de manera coherente.
