let usedAmount = 850;
let totalBudget = 2000;

let percentage = (usedAmount / totalBudget) * 100;
let progressBar = document.getElementById("progressBar");

progressBar.style.width = percentage + "%";

// Change color based on usage
if (percentage < 50) {
  progressBar.style.background = "green";
} else if (percentage < 80) {
  progressBar.style.background = "orange";
} else {
  progressBar.style.background = "red";
}