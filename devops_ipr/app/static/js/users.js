document.addEventListener('DOMContentLoaded', () => {

    document.getElementById('createUserForm').addEventListener('submit', e => {
      e.preventDefault();
      fetch('/admin/users/create', {
        method: 'POST',
        body: new FormData(e.target)
      }).then(() => location.reload());
    });
  
    document.querySelectorAll('.edit-user-btn').forEach(btn => {
      btn.onclick = () => {
        edit_user_id.value = btn.dataset.id;
        edit_username.value = btn.dataset.username;
        edit_role.value = btn.dataset.role;
      };
    });
  
    document.getElementById('editUserForm').addEventListener('submit', e => {
      e.preventDefault();
      fetch(`/admin/users/edit/${edit_user_id.value}`, {
        method: 'POST',
        body: new FormData(e.target)
      }).then(() => location.reload());
    });
  
    document.querySelectorAll('.delete-user-btn').forEach(btn => {
      btn.onclick = () => {
        if(confirm('Удалить пользователя?')){
          fetch(`/admin/users/delete/${btn.dataset.id}`, {method:'POST'})
            .then(() => location.reload());
        }
      };
    });
  
  });
  