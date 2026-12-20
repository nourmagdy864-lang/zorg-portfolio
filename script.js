// ===============================
// ZORG Website Script
// ===============================


// Cursor

const cursor = document.querySelector(".cursor");


document.addEventListener("mousemove",(e)=>{

    cursor.style.left = e.clientX + "px";
    cursor.style.top = e.clientY + "px";

});



function cursorGrow(){

    cursor.style.transform =
    "translate(-50%,-50%) scale(2)";

}



function cursorNormal(){

    cursor.style.transform =
    "translate(-50%,-50%) scale(1)";

}






// ===============================
// Projects Gallery
// ===============================


const gallery = document.getElementById("gallery");


const featuredProjects = [
    {"image": "website-linguini-card.webp", "title": "Linguini", "type": "Restaurant website", "href": "https://nourmagdy864-lang.github.io/langueni/", "added": "2026-12-17T18:54:10+02:00"},
    {"image": "website-kushk-card.webp", "title": "Kushk Cashier", "type": "Cashier web app", "href": "https://nourmagdy864-lang.github.io/kushk-cashier/kushk_cashier.html", "added": "2026-12-17T18:54:10+02:00"},
    {"image": "website-office-card.webp", "title": "ZORG OS 3D", "type": "Virtual office demo", "href": "https://nourmagdy864-lang.github.io/zorg-os/3d/", "added": "2026-12-17T18:54:10+02:00"},
    {"image": "website-sofra-card.webp", "title": "سُفرة", "type": "Restaurant website demo", "href": "https://nourmagdy864-lang.github.io/sofra/", "added": "2026-12-17T18:54:10+02:00"},
    {"image": "website-zorg-media-card.webp", "title": "ZORG Media", "type": "Agency website", "href": "https://nourmagdy864-lang.github.io/zorg-site/", "added": "2026-12-17T18:54:10+02:00"},
    {"image": "website-baba-card.webp", "title": "BABA Café", "type": "Café website & digital menu", "href": "https://baba-cafe-menu.surge.sh/", "added": "2026-12-17T19:11:47+02:00"},
    {"image": "app-kurasa-card.webp", "title": "الكراسة الصفراء", "type": "Android app", "app": true, "added": "2026-12-17T19:18:11+02:00"},
    {"video": "senyorita-ad.mp4", "poster": "senyorita-ad-poster.jpg", "title": "سينيوريتا", "type": "Restaurant website · ad", "vertical": true, "added": "2026-12-19T21:15:21+02:00"},
    {"image": "website-kushk-menu-card.webp", "title": "مطعم الكشك", "type": "Restaurant website & digital menu", "href": "https://nourmagdy864-lang.github.io/kushk/", "added": "2026-12-20T04:11:00+02:00"}
];

/* Newest first: every featured card carries the date it was added, and the grid sorts on
   that date, so a new card lands at the top by itself. Cards added in the same batch keep
   the order they are listed in. To add one: give it "added" and put it wherever you like. */
const featuredOrdered = [...featuredProjects].sort((a, b) =>
    (b.added || "").localeCompare(a.added || "")
);

const legacyImages = [
    "project1.jpg",
    "project2.jpg",
    "project3.jpg",
    "project4.jpg",
    "project5.jpg",
    "project6.jpg",
    "project7.jpg",
    "project8.jpg",
    "project9.jpg",
    "project10.jpg",
    "project11.jpg",
    "project12.jpg",
    "project13.jpg",
    "project14.jpg",
    "project15.jpg",
    "project16.jpg",
    "project17.jpg",
    "project18.png",
    "project19.png",
    "project20.png",
    "project21.png",
    "project22.png",
    "project23.png",
    "project24.png",
    "project25.png",
    "project26.png",
    "project27.png",
    "project28.png",
    "project29.png",
    "project30.png"
];

const legacyProjects = legacyImages.map((image, index) => ({
    image,
    title: `Project ${index + 1}`,
    type: "ZORG Creative Work"
}));

const projects = [
    ...featuredOrdered,
    ...legacyProjects.slice(5),
    ...legacyProjects.slice(0, 5)
];

const galleryCards = document.createDocumentFragment();

for (const project of projects) {
    const card = document.createElement(project.href ? "a" : "div");
    card.className = "project-card";

    let photo;

    if (project.video) {
        /* A vertical clip: the whole frame stays visible, with a blurred still of the same
           frame filling the sides, so the card keeps the gallery's size and shape. */
        card.classList.add("project-video");
        card.style.setProperty("--poster", `url(assets/images/${project.poster})`);

        photo = document.createElement("video");
        photo.className = "project-video-el";
        photo.muted = true;
        photo.loop = true;
        photo.playsInline = true;
        photo.setAttribute("muted", "");
        photo.setAttribute("playsinline", "");
        photo.setAttribute("webkit-playsinline", "");
        photo.setAttribute("preload", "none");
        photo.setAttribute("poster", `assets/images/${project.poster}`);
        photo.setAttribute("aria-label", `${project.title} — ${project.type}`);

        const source = document.createElement("source");
        source.src = `assets/video/${project.video}`;
        source.type = "video/mp4";
        photo.append(source);
    } else {
        photo = document.createElement("img");
        photo.className = "project-image";
        photo.src = `assets/images/${project.image}`;
        photo.alt = "";
    }

    if (project.href) {
        card.classList.add("project-link");
        card.href = project.href;
    }

    if (project.app) {
        card.classList.add("project-app");
    }

    const overlay = document.createElement("div");
    overlay.className = "overlay";
    const heading = document.createElement("h3");
    heading.textContent = project.title;
    const description = document.createElement("p");
    description.textContent = project.type;
    overlay.append(heading, description);
    card.append(photo, overlay);
    galleryCards.append(card);
}

gallery.append(galleryCards);



// ===============================
// Gallery video tiles
// ===============================


const galleryVideos = document.querySelectorAll(".project-video-el");


if (galleryVideos.length) {

    const start = (video) => {
        const playing = video.play();
        if (playing && typeof playing.catch === "function") playing.catch(() => {});
    };

    if ("IntersectionObserver" in window) {

        const watcher = new IntersectionObserver((entries) => {
            entries.forEach((entry) => {
                const video = entry.target;
                if (entry.isIntersecting) {
                    start(video);
                } else {
                    video.pause();
                }
            });
        }, { threshold: 0.35 });

        galleryVideos.forEach((video) => watcher.observe(video));

    } else {

        galleryVideos.forEach(start);

    }

    /* Tapping the tile pauses or resumes it, the way a phone plays a clip in place. */
    galleryVideos.forEach((video) => {
        video.addEventListener("click", () => {
            if (video.paused) start(video);
            else video.pause();
        });
    });

}





// ===============================
// Cursor Hover
// ===============================


setTimeout(()=>{


const hoverElements = document.querySelectorAll(
"a, button, .project-card, img"
);



hoverElements.forEach(el=>{


el.addEventListener(
"mouseenter",
cursorGrow
);



el.addEventListener(
"mouseleave",
cursorNormal
);



});



},500);







// ===============================
// 3D Card Movement
// ===============================


setTimeout(()=>{


const cards =
document.querySelectorAll(".project-card");



cards.forEach(card=>{


card.addEventListener(
"mousemove",
(e)=>{


const rect =
card.getBoundingClientRect();



const x =
e.clientX - rect.left;


const y =
e.clientY - rect.top;



const rotateX =
(y - rect.height/2) / 8;


const rotateY =
(rect.width/2 - x) / 8;



card.style.transform =

`
perspective(700px)
rotateX(${rotateX}deg)
rotateY(${rotateY}deg)
scale(1.03)
`;



});





card.addEventListener(
"mouseleave",
()=>{


card.style.transform =
"";

});


});


},500);






// ===============================
// Lightbox
// ===============================

const lightbox = document.getElementById("lightbox");
const lightboxImg = document.getElementById("lightbox-img");
const close = document.querySelector(".close");


// فتح الصورة
document.addEventListener("click", function(e){

    if(e.target.classList.contains("project-image") && !e.target.closest(".project-link")){

        lightbox.classList.add("active");
        lightboxImg.src = e.target.src;

    }

});


// قفل الصورة
close.onclick = function(){

    lightbox.classList.remove("active");

};


// قفل بالضغط خارج الصورة
lightbox.onclick = function(e){

    if(e.target === lightbox){

        lightbox.classList.remove("active");

    }

};
// ===============================
// Buttons
// ===============================


function goProjects(){

document
.getElementById("projects")
.scrollIntoView({

behavior:"smooth"

});

}



function goContact(){

document
.getElementById("contact")
.scrollIntoView({

behavior:"smooth"

});

}// ===============================
// Stats Counter Animation
// ===============================

const counters = document.querySelectorAll(".stat-box h2");


counters.forEach(counter => {

let target = counter.innerText;

let number = parseInt(target);


let count = 0;


let speed = number / 80;


let update = setInterval(()=>{


count += speed;


if(count >= number){

count = number;

clearInterval(update);

}


counter.innerText =
Math.floor(count) + target.replace(/[0-9]/g,"");


},20);


});// Scroll Reveal Animation

const revealElements = document.querySelectorAll(
"section, .project-card, .service-card, .testimonial-card, .stat-box"
);


window.addEventListener("scroll", ()=>{

revealElements.forEach(el=>{

const position = el.getBoundingClientRect().top;

const screen = window.innerHeight - 100;


if(position < screen){

el.classList.add("show");

}

});

});
