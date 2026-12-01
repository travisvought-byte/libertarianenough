/* AI bias leaderboard: sort the board by any column. Each number cell carries its sort value in data-v. */
(function () {
  var table = document.getElementById("lbtable");
  if (!table) return;
  var status = document.getElementById("lbstatus");
  var body = table.tBodies[0];
  var heads = table.tHead.rows[0].cells;
  function val(row, col, type) {
    var cell = row.cells[col];
    if (!cell) return null;
    if (type === "n") {
      var v = cell.getAttribute("data-v");
      return v === null || v === "" ? null : parseFloat(v);
    }
    return cell.textContent.trim().toLowerCase();
  }
  Array.prototype.forEach.call(table.querySelectorAll("button.lbsort"), function (btn) {
    btn.addEventListener("click", function () {
      var th = btn.parentNode, col = +btn.getAttribute("data-col"), type = btn.getAttribute("data-type");
      var dir = th.getAttribute("aria-sort") === "ascending" ? "descending" : "ascending";
      Array.prototype.forEach.call(heads, function (h) { h.removeAttribute("aria-sort"); });
      th.setAttribute("aria-sort", dir);
      var rows = Array.prototype.slice.call(body.rows);
      rows.sort(function (a, b) {
        var x = val(a, col, type), y = val(b, col, type);
        // Rows with nothing to score always go last, whichever way you sort.
        if (x === null || y === null) return (x === null) - (y === null);
        var c = x < y ? -1 : x > y ? 1 : 0;
        return dir === "ascending" ? c : -c;
      });
      rows.forEach(function (r) { body.appendChild(r); });
      if (status) status.textContent = "Sorted by " + btn.textContent.trim() + ", " + (dir === "ascending" ? "lowest first" : "highest first") + ".";
    });
  });
})();
