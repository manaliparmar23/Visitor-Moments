const picker = document.getElementById("photos");
const preview = document.getElementById("file-preview");
if (picker && preview) {
  picker.addEventListener("change", () => {
    preview.innerHTML = "";
    const files = Array.from(picker.files || []);
    if (files.length > 10) {
      alert("Please select no more than 10 photos.");
      picker.value = "";
      return;
    }
    files.forEach(file => {
      if (file.size > 10 * 1024 * 1024) {
        alert(`${file.name} is larger than 10 MB.`);
        picker.value = "";
        preview.innerHTML = "";
        return;
      }
      if (!file.type.startsWith("image/")) return;
      const image = document.createElement("img");
      image.alt = "Selected photo preview";
      image.src = URL.createObjectURL(file);
      preview.appendChild(image);
    });
  });
}
