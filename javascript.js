let editId = null;

// Toast Notification
function toast(message) {
    const toast = document.getElementById("toast");

    toast.innerText = message;
    toast.style.display = "block";

    setTimeout(() => {
        toast.style.display = "none";
    }, 2500);
}

// Dark Mode
function toggleTheme() {

    document.body.classList.toggle("dark");

    if (document.body.classList.contains("dark")) {
        document.body.style.background = "#0f172a";
        document.body.style.color = "white";
    } else {
        document.body.style.background =
            "linear-gradient(135deg,#eff6ff,#f8fafc,#e0e7ff)";
        document.body.style.color = "black";
    }
}

// Load Dashboard Stats
async function loadStats() {

    const response = await fetch("/stats");
    const data = await response.json();

    document.getElementById("totalNotes").innerText = data.total;
    document.getElementById("workNotes").innerText = data.work;
    document.getElementById("personalNotes").innerText = data.personal;
    document.getElementById("studyNotes").innerText = data.study;
}

// Save Note
async function saveNote() {

    const title = document.getElementById("title").value;
    const content = document.getElementById("content").value;
    const category = document.getElementById("category").value;

    if (title.trim() === "") {
        toast("Title is required");
        return;
    }

    await fetch("/save", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            id: editId,
            title: title,
            content: content,
            category: category
        })
    });

    editId = null;

    document.getElementById("title").value = "";
    document.getElementById("content").value = "";

    toast("Note Saved Successfully");

    loadNotes();
    loadStats();
}

// Edit Note
function editNote(note) {

    editId = note.id;

    document.getElementById("title").value = note.title;
    document.getElementById("content").value = note.content;
    document.getElementById("category").value = note.category;

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}

// Delete Note
async function deleteNote(id) {

    const confirmDelete = confirm("Delete this note?");

    if (!confirmDelete) {
        return;
    }

    await fetch(`/delete/${id}`, {
        method: "DELETE"
    });

    toast("Note Deleted");

    loadNotes();
    loadStats();
}

// Load Notes
async function loadNotes() {

    const search =
        document.getElementById("search")
        .value
        .toLowerCase();

    const response = await fetch("/notes");
    const notes = await response.json();

    let html = "";

    const filteredNotes = notes.filter(note =>
        note.title.toLowerCase().includes(search) ||
        note.content.toLowerCase().includes(search)
    );

    if (filteredNotes.length === 0) {

        html = `
        <div class="glass p-10 rounded-2xl text-center">
            <h2 class="text-4xl mb-2">📒</h2>
            <p>No Notes Found</p>
        </div>
        `;

        document.getElementById("notes").innerHTML = html;
        return;
    }

    filteredNotes.forEach(note => {

        html += `
        <div class="glass note-card fade-in p-5 rounded-2xl">

            <div class="flex justify-between items-center">

                <h3 class="font-bold text-xl">
                    ${note.title}
                </h3>

                <span class="bg-blue-100 text-blue-600 px-3 py-1 rounded-full text-sm">
                    ${note.category}
                </span>

            </div>

            <p class="mt-3">
                ${note.content}
            </p>

            <div class="flex justify-between items-center mt-4">

                <small>
                    ${note.created_at}
                </small>

                <div class="space-x-2">

                    <button
                        onclick='editNote(${JSON.stringify(note)})'
                        class="bg-amber-500 text-white px-3 py-2 rounded-lg">
                        Edit
                    </button>

                    <button
                        onclick="deleteNote(${note.id})"
                        class="bg-red-500 text-white px-3 py-2 rounded-lg">
                        Delete
                    </button>

                </div>

            </div>

        </div>
        `;
    });

    document.getElementById("notes").innerHTML = html;
}

// Search Notes
function searchNotes() {
    loadNotes();
}

// Initialize
window.onload = () => {
    loadNotes();
    loadStats();
};