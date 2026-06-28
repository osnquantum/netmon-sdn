const delay = document.getElementById("delay");
const loss = document.getElementById("loss");
const pdr = document.getElementById("pdr");
const bandwidth = document.getElementById("bandwidth");
const cpu = document.getElementById("cpu");
const memory = document.getElementById("memory");
const routing = document.getElementById("routing");
const events = document.getElementById("events");

function createChart(id,label,color){

    return new Chart(
        document.getElementById(id),
        {
            type:"line",

            data:{
                labels:[],
                datasets:[{
                    label:label,
                    data:[],
                    borderColor:color,
                    borderWidth:2,
                    fill:false,
                    tension:.3
                }]
            },

            options:{
                responsive:true,
                animation:false,
                scales:{
                    y:{
                        beginAtZero:true
                    }
                }
            }
        }
    );

}

const delayChart=createChart(
    "delayChart",
    "Delay (ms)",
    "#38bdf8"
);

const lossChart=createChart(
    "lossChart",
    "Packet Loss (%)",
    "#ef4444"
);

const bandwidthChart=createChart(
    "bandwidthChart",
    "Bandwidth (%)",
    "#22c55e"
);

const systemChart=new Chart(

document.getElementById("systemChart"),

{

type:"line",

data:{

labels:[],

datasets:[

{

label:"CPU",

data:[],

borderColor:"#f59e0b",

fill:false

},

{

label:"Memory",

data:[],

borderColor:"#8b5cf6",

fill:false

}

]

},

options:{

responsive:true,

animation:false,

scales:{

y:{

beginAtZero:true

}

}

}

}

);

function addPoint(chart,value){

chart.data.labels.push(
new Date().toLocaleTimeString()
);

chart.data.datasets[0].data.push(value);

if(chart.data.labels.length>20){

chart.data.labels.shift();

chart.data.datasets[0].data.shift();

}

chart.update();

}

async function updateDashboard(){

try{

const response=await fetch("/metrics");

const data=await response.json();

delay.innerHTML=data.delay_ms+" ms";

loss.innerHTML=data.packet_loss+" %";

pdr.innerHTML=data.pdr+" %";

bandwidth.innerHTML=data.bandwidth_utilization+" %";

cpu.innerHTML=data.cpu_usage+" %";

memory.innerHTML=data.memory_usage+" %";

routing.innerHTML=data.routing_overhead;

addPoint(
delayChart,
data.delay_ms
);

addPoint(
lossChart,
data.packet_loss
);

addPoint(
bandwidthChart,
data.bandwidth_utilization
);

systemChart.data.labels.push(
new Date().toLocaleTimeString()
);

systemChart.data.datasets[0].data.push(
data.cpu_usage
);

systemChart.data.datasets[1].data.push(
data.memory_usage
);

if(systemChart.data.labels.length>20){

systemChart.data.labels.shift();

systemChart.data.datasets[0].data.shift();

systemChart.data.datasets[1].data.shift();

}

systemChart.update();

events.innerHTML=
new Date().toLocaleTimeString()+
" : Metrics Updated<br>"+
events.innerHTML;

}
catch(error){

console.log(error);

}

}

setInterval(
updateDashboard,
1000
);

updateDashboard();
