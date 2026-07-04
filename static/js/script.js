function updateClock(){

    const now = new Date();

    document.getElementById("clock").innerHTML =
    now.toLocaleDateString()+"<br>"+now.toLocaleTimeString();

}

setInterval(updateClock,1000);

updateClock();

function togglePassword(id) {

    let password = document.getElementById(id);

    if (password.type === "password") {
        password.type = "text";
    } else {
        password.type = "password";
    }

}