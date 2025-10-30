document.addEventListener('DOMContentLoaded', function() {
    const button = document.createElement('button');
    button.innerText = 'Export to CSV';
    button.classList.add('button', 'btn', 'btn-primary');
    button.style.margin = '10px';

    button.addEventListener('click', function() {
        // Trigger the export action
        const action = document.querySelector('select[name="_action"]');
        if (action) {
            action.value = 'export_to_csv';
            document.querySelector('form').submit();
        }
    });

    const actionsBox = document.querySelector('.object-tools');
    if (actionsBox) {
        actionsBox.appendChild(button);
    }
});
