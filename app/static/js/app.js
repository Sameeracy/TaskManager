document.addEventListener("DOMContentLoaded", () => {
  // Mobile sidebar toggle
  const sidebar = document.getElementById("sidebar");
  const sidebarToggle = document.getElementById("sidebarToggle");
  const sidebarBackdrop = document.getElementById("sidebarBackdrop");

  const closeSidebar = () => {
    if (!sidebar || !sidebarBackdrop) return;
    sidebar.classList.remove("open");
    sidebarBackdrop.classList.remove("show");
  };

  if (sidebarToggle && sidebar && sidebarBackdrop) {
    sidebarToggle.addEventListener("click", () => {
      sidebar.classList.toggle("open");
      sidebarBackdrop.classList.toggle("show");
    });

    sidebarBackdrop.addEventListener("click", closeSidebar);

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") {
        closeSidebar();
      }
    });
  }

  // Delete confirmation modal wiring
  const deleteModal = document.getElementById("deleteTaskModal");
  if (deleteModal) {
    deleteModal.addEventListener("show.bs.modal", (event) => {
      const trigger = event.relatedTarget;
      if (!trigger) return;

      const deleteUrl = trigger.getAttribute("data-delete-url") || "";
      const taskTitle = trigger.getAttribute("data-task-title") || "this task";

      const form = document.getElementById("deleteTaskForm");
      const titleEl = document.getElementById("deleteTaskTitle");

      if (form) form.setAttribute("action", deleteUrl);
      if (titleEl) titleEl.textContent = `"${taskTitle}"`;
    });
  }

  // Auto-submit inline status dropdowns
  document.querySelectorAll('select[data-auto-submit="true"]').forEach((select) => {
    select.addEventListener("change", () => {
      if (select.form) {
        select.form.submit();
      }
    });
  });

  // Live description character counter
  const descriptionField = document.getElementById("description");
  const descCounter = document.getElementById("descCounter");
  if (descriptionField && descCounter) {
    const maxLen = parseInt(descriptionField.getAttribute("maxlength") || "2000", 10);
    const updateCount = () => {
      descCounter.textContent = `${descriptionField.value.length} / ${maxLen}`;
    };
    updateCount();
    descriptionField.addEventListener("input", updateCount);
  }

  // Auto-dismiss success/info flash alerts after 5 seconds
  document.querySelectorAll(".flash-alert.alert-success, .flash-alert.alert-info").forEach((alertEl) => {
    setTimeout(() => {
      if (window.bootstrap && window.bootstrap.Alert) {
        const instance = window.bootstrap.Alert.getOrCreateInstance(alertEl);
        instance.close();
      }
    }, 5000);
  });
});
