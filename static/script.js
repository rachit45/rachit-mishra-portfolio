// =========================================================
// NAVBAR MOBILE MENU
// =========================================================

const menuBtn = document.getElementById("menuBtn");
const navLinks = document.getElementById("navLinks");

if (menuBtn) {

    menuBtn.addEventListener("click", () => {

        navLinks.classList.toggle("active");

    });

}


document.querySelectorAll("#navLinks a").forEach(link => {

    link.addEventListener("click", () => {

        navLinks.classList.remove("active");

    });

});


// =========================================================
// BACK TO TOP
// =========================================================

const backToTop = document.getElementById("backToTop");

window.addEventListener("scroll", () => {

    if (window.scrollY > 500) {

        backToTop.classList.add("show");

    } else {

        backToTop.classList.remove("show");

    }

});


backToTop.addEventListener("click", () => {

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });

});


// =========================================================
// AI CHAT
// =========================================================

const chatForm = document.getElementById("chatForm");
const chatInput = document.getElementById("chatInput");
const chatMessages = document.getElementById("chatMessages");
const sendButton = document.getElementById("sendButton");


// ---------------------------------------------------------
// ADD MESSAGE
// ---------------------------------------------------------

function addMessage(message, type = "bot") {

    const wrapper = document.createElement("div");

    wrapper.className =
        type === "user"
            ? "message user-message"
            : "message bot-message";


    const avatar = document.createElement("div");

    avatar.className = "message-avatar";

    avatar.innerHTML =
        type === "user"
            ? '<i class="fas fa-user"></i>'
            : '<i class="fas fa-robot"></i>';


    const content = document.createElement("div");

    content.className = "message-content";


    // Basic formatting
    content.innerHTML = message
        .replace(/\n/g, "<br>")
        .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");


    wrapper.appendChild(avatar);

    wrapper.appendChild(content);

    chatMessages.appendChild(wrapper);


    chatMessages.scrollTop =
        chatMessages.scrollHeight;

}


// =========================================================
// TYPING MESSAGE
// =========================================================

function addTypingMessage() {

    const wrapper = document.createElement("div");

    wrapper.className = "message bot-message";

    wrapper.id = "typingMessage";


    const avatar = document.createElement("div");

    avatar.className = "message-avatar";

    avatar.innerHTML =
        '<i class="fas fa-robot"></i>';


    const content = document.createElement("div");

    content.className = "message-content";

    content.innerHTML =
        '<i class="fas fa-spinner fa-spin"></i> Thinking...';


    wrapper.appendChild(avatar);

    wrapper.appendChild(content);

    chatMessages.appendChild(wrapper);


    chatMessages.scrollTop =
        chatMessages.scrollHeight;

}


// =========================================================
// REMOVE TYPING
// =========================================================

function removeTypingMessage() {

    const typing =
        document.getElementById("typingMessage");

    if (typing) {

        typing.remove();

    }

}


// =========================================================
// SEND MESSAGE
// =========================================================

async function sendMessage(message) {

    if (!message || !message.trim()) {

        return;

    }


    addMessage(
        message,
        "user"
    );


    addTypingMessage();


    chatInput.disabled = true;

    sendButton.disabled = true;


    try {

        const response = await fetch(
            "/api/chat",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    message: message.trim()
                })
            }
        );


        const data = await response.json();


        removeTypingMessage();


        if (data.reply) {

            addMessage(
                data.reply,
                "bot"
            );

        } else {

            addMessage(
                "Sorry, I could not understand that.",
                "bot"
            );

        }

    }

    catch (error) {

        console.error(
            "Chat error:",
            error
        );


        removeTypingMessage();


        addMessage(
            "Sorry, something went wrong. Please try again.",
            "bot"
        );

    }


    chatInput.disabled = false;

    sendButton.disabled = false;

    chatInput.focus();

}


// =========================================================
// FORM SUBMIT
// =========================================================

if (chatForm) {

    chatForm.addEventListener(
        "submit",
        async (event) => {

            event.preventDefault();


            const message =
                chatInput.value.trim();


            if (!message) {

                return;

            }


            chatInput.value = "";


            await sendMessage(message);

        }
    );

}


// =========================================================
// QUICK QUESTIONS
// =========================================================

document
    .querySelectorAll(".quick-questions button")
    .forEach(button => {

        button.addEventListener(
            "click",
            async () => {

                const question =
                    button.dataset.question;


                if (question) {

                    await sendMessage(question);

                }

            }
        );

    });


// =========================================================
// ENTER KEY
// =========================================================

if (chatInput) {

    chatInput.addEventListener(
        "keydown",
        event => {

            if (
                event.key === "Enter" &&
                !event.shiftKey
            ) {

                event.preventDefault();

                chatForm.dispatchEvent(
                    new Event("submit")
                );

            }

        }
    );

}