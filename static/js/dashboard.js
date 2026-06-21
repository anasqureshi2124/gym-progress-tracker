const workoutCtx =
document.getElementById('workoutChart');

new Chart(workoutCtx, {

type:'bar',

data:{

labels:chartLabels,

datasets:[{

label:'Workouts',

data:workoutData

}]
}

});

const weightCtx =
document.getElementById('weightChart');

new Chart(weightCtx, {

type:'line',

data:{

labels:chartLabels,

datasets:[{

label:'Average Weight Lifted',

data:weightData,

fill:true

}]
}

});
