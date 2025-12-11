const $$ = (s, p=document) => p.querySelector(s);
const $$$ = (s, p=document) => [...p.querySelectorAll(s)];

const isEmail = v => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v.trim());

function setFieldState(input, ok, msg){
  const row = input.closest(".form-row");
  const err = row ? row.querySelector(".field-error") : null;
  const good = row ? row.querySelector(".field-ok") : null;

  input.classList.remove("is-invalid","is-valid");
  if(ok){
    input.classList.add("is-valid");
    if(good){ good.style.display="block"; good.textContent="Looks good"; }
    if(err){ err.style.display="none"; }
  }else{
    input.classList.add("is-invalid");
    if(err){ err.style.display="block"; err.textContent=msg; }
    if(good){ good.style.display="none"; }
  }
  return ok;
}

function bindRegister(){
  const form = $$("#registerForm");
  if(!form) return;

  const name = $$("#regName");
  const email = $$("#regEmail");
  const pass = $$("#regPass");
  const pass2 = $$("#regPass2");
  const role = $$("#regRole");

  function validate(){
    let ok = true;
    ok &= setFieldState(name, name.value.trim().length>=3, "Name must be at least 3 letters");
    ok &= setFieldState(email, isEmail(email.value), "Enter a valid email");
    ok &= setFieldState(pass, pass.value.length>=6, "Password must be 6+ characters");
    ok &= setFieldState(pass2, pass2.value === pass.value && pass2.value.length>=6, "Passwords do not match");
    ok &= setFieldState(role, role.value !== "", "Please choose account type");
    return !!ok;
  }

  [name,email,pass,pass2,role].forEach(i => i.addEventListener("input", validate));

  form.addEventListener("submit", (e)=>{
    if(!validate()) e.preventDefault();
  });
}

function bindLogin(){
  const form = $$("#loginForm");
  if(!form) return;

  const email = $$("#loginEmail");
  const pass = $$("#loginPass");

  function validate(){
    let ok = true;
    ok &= setFieldState(email, isEmail(email.value), "Enter a valid email");
    ok &= setFieldState(pass, pass.value.length>=6, "Password must be 6+ characters");
    return !!ok;
  }
  [email,pass].forEach(i => i.addEventListener("input", validate));

  form.addEventListener("submit",(e)=>{
    if(!validate()) e.preventDefault();
  });
}

function bindAddService(){
  const form = $$("#serviceForm");
  if(!form) return;

  const title = $$("#svcTitle");
  const desc = $$("#svcDesc");
  const cat = $$("#svcCategory");
  const duration = $$("#svcDuration");
  const price = $$("#svcPrice");
  const currency = $$("#svcCurrency");
  const image = $$("#svcImage");

  function validate(){
    let ok = true;
    ok &= setFieldState(title, title.value.trim().length>=3, "Title must be 3+ characters");
    ok &= setFieldState(desc, desc.value.trim().length>=10, "Description should be 10+ characters");
    ok &= setFieldState(cat, cat.value !== "", "Choose a category");
    ok &= setFieldState(duration, Number(duration.value)>0, "Duration must be positive");
    ok &= setFieldState(price, Number(price.value)>0, "Price must be positive");
    ok &= setFieldState(currency, currency.value.trim().length>=1, "Currency required");

    if(image && image.files.length){
      const f = image.files[0];
      const okType = ["image/png","image/jpeg","image/jpg","image/webp"].includes(f.type);
      const okSize = f.size <= 2*1024*1024;
      ok &= setFieldState(image, okType && okSize, "Image must be PNG/JPG/WEBP and ≤2MB");
    }
    return !!ok;
  }

  [title,desc,cat,duration,price,currency].forEach(i=>i.addEventListener("input", validate));
  if(image) image.addEventListener("change", validate);

  form.addEventListener("submit",(e)=>{
    if(!validate()) e.preventDefault();
  });
}

function bindExploreFilters(){
  const search = $$("#filterSearch");
  const cat = $$("#filterCategory");
  const minP = $$("#filterMinPrice");
  const cards = $$$(".js-serviceCard");

  if(!search || !cat || cards.length===0) return;

  function apply(){
    const q = search.value.trim().toLowerCase();
    const c = cat.value.toLowerCase();
    const m = Number(minP.value || 0);

    cards.forEach(card=>{
      const title = card.dataset.title.toLowerCase();
      const category = card.dataset.category.toLowerCase();
      const price = Number(card.dataset.price || 0);

      const matchTitle = !q || title.includes(q);
      const matchCat = !c || category === c;
      const matchPrice = price >= m;

      card.style.display = (matchTitle && matchCat && matchPrice) ? "block" : "none";
    });
  }

  [search,cat,minP].forEach(i=>i.addEventListener("input", apply));
  $$("#filterApply")?.addEventListener("click",(e)=>{ e.preventDefault(); apply(); });
}

document.addEventListener("DOMContentLoaded", ()=>{
  bindRegister();
  bindLogin();
  bindAddService();
  bindExploreFilters();

  $$$(".flash .close").forEach(btn=>{
    btn.addEventListener("click", ()=> btn.closest(".flash").remove());
  });
});
