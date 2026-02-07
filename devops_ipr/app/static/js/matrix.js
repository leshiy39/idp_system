document.addEventListener('DOMContentLoaded', function() {

    // -------------------
    // Отметка компетенции пользователем
    // -------------------
    document.querySelectorAll('.competency-checkbox').forEach(cb => {
        cb.addEventListener('change', function() {
            const id = this.dataset.id;
            const url = this.checked ? `/competency/mark/${id}` : `/competency/unmark/${id}`;
            fetch(url, {method:'POST'})
                .then(r => r.json())
                .then(data => { if(data.success) console.log('Updated'); });
        });
    });

    // -------------------
    // Запрос задачи
    // -------------------
    const taskForm = document.getElementById('taskForm');
    document.querySelectorAll('.request-task-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            document.getElementById('competency_id').value = this.dataset.id;
        });
    });
    if(taskForm){
        taskForm.addEventListener('submit', function(e){
            e.preventDefault();
            const formData = new FormData(this);
            const comp_id = formData.get('competency_id');
            fetch(`/task/request/${comp_id}`, {method:'POST', body: formData})
                .then(r => r.json())
                .then(data => {
                    if(data.success){
                        alert('Запрос отправлен');
                        var modalEl = document.getElementById('taskModal');
                        var modal = bootstrap.Modal.getInstance(modalEl);
                        modal.hide();
                    }
                });
        });
    }

    // -------------------
    // Создание компетенции (админ)
    // -------------------
    const createForm = document.getElementById('createForm');
    if(createForm){
        createForm.addEventListener('submit', function(e){
            e.preventDefault();
            const formData = new FormData(this);
            fetch('/competency/create', {method:'POST', body: formData})
                .then(r => r.json())
                .then(data => {
                    if(data.success){
                        alert('Компетенция создана');
                        location.reload();
                    } else {
                        alert('Ошибка: ' + data.error);
                    }
                });
        });
    }

    // -------------------
    // Редактирование компетенции (админ)
    // -------------------
    const editForm = document.getElementById('editForm');
    document.querySelectorAll('.edit-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const row = btn.closest('tr');
            document.getElementById('edit_id').value = btn.dataset.id;
            document.getElementById('edit_group').value = row.children[0].textContent;
            document.getElementById('edit_subcompetency').value = row.children[1].textContent;
            document.getElementById('edit_level').value = row.children[2].textContent;
            document.getElementById('edit_description').value = row.children[3].textContent;
            // вопрос можно оставить пустым, админ заполнит вручную
            document.getElementById('edit_question').value = '';
        });
    });

    if(editForm){
        editForm.addEventListener('submit', function(e){
            e.preventDefault();
            const id = document.getElementById('edit_id').value;
            const formData = new FormData(this);
            fetch(`/competency/edit/${id}`, {method:'POST', body: formData})
                .then(r => r.json())
                .then(data => {
                    if(data.success){
                        alert('Компетенция обновлена');
                        location.reload();
                    } else {
                        alert('Ошибка: ' + data.error);
                    }
                });
        });
    }

    // -------------------
    // Удаление компетенции (админ)
    // -------------------
    document.querySelectorAll('.delete-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            if(confirm('Удалить эту компетенцию?')){
                const id = btn.dataset.id;
                fetch(`/competency/delete/${id}`, {method:'POST'})
                    .then(r => r.json())
                    .then(data => {
                        if(data.success){
                            alert('Компетенция удалена');
                            location.reload();
                        } else {
                            alert('Ошибка: ' + data.error);
                        }
                    });
            }
        });
    });

});
