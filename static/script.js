// File name display
document.getElementById('pdf_file').addEventListener('change', function(e) {
    const fileInfo = document.getElementById('fileInfo');
    if (this.files.length > 0) {
        fileInfo.style.display = 'block';
        const size = (this.files[0].size / 1024).toFixed(2);
        fileInfo.innerHTML = '📎 Selected: ' + this.files[0].name + ' (' + size + ' KB)';
    } else {
        fileInfo.style.display = 'none';
    }
});
