const login=()=>{cy.visit('/');cy.get('[name=usuario]').type('ana');cy.get('[name=password]').type('NutriDemo2026!');cy.contains('button','Ingresar').click();cy.contains('Mi cocina').should('be.visible');};
const ingrediente=(nombre,precio)=>{cy.get('[name=nombre]').type(nombre);cy.get('[name=precio]').type(String(precio));cy.get('[name=calorias]').type('100');cy.contains('button','Guardar ingrediente').click();cy.contains('b',nombre).should('be.visible');};
it('PE-01 inicia sesión',()=>login());
it('PE-02 registra ingrediente',()=>{login();ingrediente('Arroz '+Date.now(),4000);});
it('PE-03 calcula receta',()=>{login();const nombre='Pollo '+Date.now();ingrediente(nombre,8000);cy.get('[name=receta]').type('Almuerzo '+Date.now());cy.get('[name=porciones]').clear().type('4');cy.get('input').filter((_,el)=>el.getAttribute('aria-label')==='Cantidad '+nombre).type('1');cy.contains('button','Crear receta').click();cy.get('[data-cy=costo-porcion]').last().should('contain','2.000');});
