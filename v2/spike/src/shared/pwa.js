if (location.protocol !== "file:") {
  const box = document.createElement("div");
  box.style.cssText = "padding:12px;text-align:center;background:#e1f4ee;color:#153d38";
  box.innerHTML = '<a href="./spike-size.html">開啟速度</a>　<a href="./spike-tools.html">功能測試</a>　<span></span>';
  document.body.prepend(box);
  const status = box.querySelector("span");
  status.textContent = "正在準備離線資料…";
  const fail = () => { status.textContent = "離線未就緒，請連網以 HTTPS 重試"; };
  if (!navigator.serviceWorker) fail();
  else navigator.serviceWorker.register("./sw.js", {updateViaCache:"none"}).then(reg => {
    function paint() {
      if (reg.waiting) status.textContent = "新版已備妥，請關閉所有測試頁再開啟";
      else if (reg.active) status.textContent = "離線已就緒";
      else if (!reg.installing) fail();
    }
    function watch() { reg.installing?.addEventListener("statechange", paint); }
    watch();
    reg.addEventListener("updatefound", watch);
    paint();
    navigator.serviceWorker.ready.then(paint);
  }).catch(fail);
}
