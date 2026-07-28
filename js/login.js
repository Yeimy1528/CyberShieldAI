const formulario = document.querySelector("form");

if(formulario){

    formulario.addEventListener("submit",(e)=>{

        const email = document.querySelector("input[type='email']").value;
        const password = document.querySelector("input[type='password']").value;

        if(email.trim()==="" || password.trim()===""){

            e.preventDefault();

            alert("Debes completar todos los campos.");

        }

    });

}

