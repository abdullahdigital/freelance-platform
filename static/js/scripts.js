/* Loader */
document.addEventListener('DOMContentLoaded', function() {
    window.addEventListener('load', function() {
        var preloader = document.getElementById("preloader");
        if (preloader) {
            preloader.style.opacity = '0';
            setTimeout(function() {
                preloader.style.display = 'none';
            }, 500); // Adjust timeout if needed to match fade-out duration
        }
    });
});
