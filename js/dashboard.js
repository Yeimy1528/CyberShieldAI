// ==========================================
// CYBERSHIELD AI v2.0
// dashboard.js
// ==========================================

document.addEventListener("DOMContentLoaded", () => {

    console.log("✅ CyberShield AI Dashboard iniciado");

    // Animación de las tarjetas
    const cards = document.querySelectorAll(".card");

    cards.forEach((card, index) => {

        card.style.opacity = "0";
        card.style.transform = "translateY(25px)";

        setTimeout(() => {

            card.style.transition = ".6s";
            card.style.opacity = "1";
            card.style.transform = "translateY(0)";

        }, index * 150);

    });

});
