import { useState } from "react";
import "./Nav.css";

export default function Nav() {
  const [open, setOpen] = useState(false);
  return (
    <nav className="nav">
      <a className="logo" href="/">Shop</a>
      <button className="menu-button" aria-expanded={open} onClick={() => setOpen(!open)}>
        Menu
      </button>
      <ul className={open ? "nav-links open" : "nav-links"}>
        <li><a href="/products">Products</a></li>
        <li><a href="/about">About</a></li>
        <li><a href="/cart">Cart</a></li>
      </ul>
    </nav>
  );
}
