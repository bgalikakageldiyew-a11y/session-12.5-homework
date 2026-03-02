function showToast(message) {
  var root = document.getElementById("toast-root");
  if (!root) return;

  root.innerHTML = "";
  var el = document.createElement("div");
  el.className = "toast";
  el.textContent = message;
  root.appendChild(el);

  setTimeout(function () {
    if (root.contains(el)) {
      root.removeChild(el);
    }
  }, 2200);
}

function handleDeleteClick(event) {
  var button = event.currentTarget;
  var bookId = button.getAttribute("data-book-id");
  var url = button.getAttribute("data-delete-url");

  if (!bookId || !url) return;

  var confirmed = window.confirm(
    "Delete this book? This action cannot be undone."
  );
  if (!confirmed) return;

  button.disabled = true;
  button.classList.add("is-loading");

  fetch(url, {
    method: "DELETE",
    headers: {
      "X-Requested-With": "fetch",
    },
  })
    .then(function (response) {
      if (!response.ok) {
        throw new Error("Request failed with status " + response.status);
      }
      return response.json();
    })
    .then(function (data) {
      if (!data || !data.success) {
        throw new Error(data && data.error ? data.error : "Unknown error");
      }

      var row = document.querySelector('tr[data-book-id="' + bookId + '"]');
      if (row && row.parentNode) {
        row.parentNode.removeChild(row);
      }

      showToast("Book deleted");
    })
    .catch(function () {
      window.alert("Sorry, something went wrong deleting this book.");
    })
    .finally(function () {
      button.disabled = false;
      button.classList.remove("is-loading");
    });
}

function wireDeleteButtons() {
  var buttons = document.querySelectorAll(".js-delete-book");
  for (var i = 0; i < buttons.length; i++) {
    buttons[i].addEventListener("click", handleDeleteClick);
  }
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", wireDeleteButtons);
} else {
  wireDeleteButtons();
}

