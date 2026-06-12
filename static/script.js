function calcular(){

fetch("/evaluar",{

method:"POST",

headers:{
"Content-Type":"application/json"
},

body:JSON.stringify({

edad:
document.getElementById(
"edad"
).value,

sexo:
document.getElementById(
"sexo"
).value

})

})

.then(
response => response.json()
)

.then(data => {

if(data.error){

alert(data.error);

return;

}

document.getElementById(
"resultadoNeurona"
).innerHTML =
data.clase;

let colorRiesgo="#22c55e";

if(data.nivel==="ALTO"){
colorRiesgo="#ef4444";
}
else if(data.nivel==="MODERADO"){
colorRiesgo="#f97316";
}
else if(data.nivel==="BAJO-MODERADO"){
colorRiesgo="#eab308";
}

document.getElementById(
"resultados"
).innerHTML =

`
<b>Edad Normalizada:</b>
${data.edad_norm}

<br><br>

<b>z:</b>
${data.z}

<br><br>

<b>σ(z):</b>
${data.sigmoide}

<br><br>

<b>Probabilidad:</b>
${data.probabilidad}%

<br><br>

<b>Clasificación:</b>
${data.clase}

<br><br>

<b>Nivel de Riesgo:</b>

<span style="
color:${colorRiesgo};
font-size:20px;
font-weight:bold;
">

${data.nivel}

</span>
`;

document.getElementById(
"interpretacion"
).innerHTML =
data.interpretacion;

});

}


function subirExcel(){

let archivo =
document.getElementById(
"archivo"
).files[0];

if(!archivo){

alert(
"Seleccione un Excel"
);

return;

}

let formData =
new FormData();

formData.append(
"archivo",
archivo
);

fetch(
"/subir_excel",
{

method:"POST",

body:formData

})

.then(
response=>response.json()
)

.then(data=>{

document.getElementById(
"estadisticas"
).innerHTML =

`
<h3>Resumen del Dataset</h3>

<b>Total Registros:</b>
${data.registros}

<br>

<b>Edad Promedio:</b>
${data.edad_prom}

<br>

<b>Edad Mínima:</b>
${data.edad_min}

<br>

<b>Edad Máxima:</b>
${data.edad_max}

<br><br>

<b>Accuracy:</b>
${data.accuracy} %
`;

document.getElementById(
"pesosModelo"
).innerHTML =

`
<b>w1 (Edad):</b>
${data.w1}

<br><br>

<b>w2 (Sexo):</b>
${data.w2}

<br><br>

<b>Bias:</b>
${data.bias}
`;

let tabla="";

if(data.tabla.length>0){

tabla += "<tr>";

Object.keys(
data.tabla[0]
).forEach(col=>{

tabla +=
`<th>${col}</th>`;

});

tabla += "</tr>";

data.tabla.forEach(fila=>{

tabla += "<tr>";

Object.values(
fila
).forEach(valor=>{

tabla +=
`<td>${valor}</td>`;

});

tabla += "</tr>";

});

}

document.getElementById(
"tablaDatos"
).innerHTML =
tabla;

document.getElementById(
"grafico"
).src =
"/static/grafico.png?"
+
new Date().getTime();

});

}