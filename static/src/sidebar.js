// Control del sidebar izquierdo
function setActiveClass(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.classList.add('menu-active');
    }
}

function removeActiveClass(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.classList.remove('menu-active');
    }
}


document.getElementById('toggleLeftSidebar').addEventListener('click', function () {
    const sidebar = document.getElementById('leftSidebar');
    sidebar.classList.toggle('hidden');
});

