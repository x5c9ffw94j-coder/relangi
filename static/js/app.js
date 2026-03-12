document.addEventListener("DOMContentLoaded", () => {
    const stats = document.querySelectorAll(
        ".experience-card, .feature-panel, .gallery-card, .dish-card, .moment-card, .menu-section-card, .visit-panel, .visit-map-card, .menu-hero-copy, .menu-hero-visual"
    );
    stats.forEach((element, index) => {
        element.style.opacity = "0";
        element.style.transform = "translateY(18px)";
        setTimeout(() => {
            element.style.transition = "opacity 360ms ease, transform 360ms ease";
            element.style.opacity = "1";
            element.style.transform = "translateY(0)";
        }, index * 70);
    });

    const cartKey = "restaurant_relangi_cart";
    const cartCountNodes = document.querySelectorAll("[data-cart-count]");
    const cartItemsNode = document.querySelector("[data-cart-items]");
    const cartTotalNode = document.querySelector("[data-cart-total]");
    const cartQuantityNode = document.querySelector("[data-cart-quantity]");
    const cartStatusNode = document.querySelector("[data-cart-status]");
    const clearCartButton = document.querySelector("[data-cart-clear]");
    const addToCartButtons = document.querySelectorAll("[data-add-to-cart]");
    const checkoutItemsNode = document.querySelector("[data-checkout-items]");
    const checkoutTotalNode = document.querySelector("[data-checkout-total]");
    const checkoutQuantityNode = document.querySelector("[data-checkout-quantity]");
    const checkoutCartJson = document.querySelector("#checkout-cart-json");
    const checkoutForm = document.querySelector("#checkout-form");
    const menuSearchInput = document.querySelector("#menu-search");
    const filterChips = document.querySelectorAll("[data-menu-filter]");
    const deliveryCards = document.querySelectorAll(".delivery-item-card");

    const readCart = () => {
        try {
            return JSON.parse(localStorage.getItem(cartKey)) || [];
        } catch (_error) {
            return [];
        }
    };

    const writeCart = (cart) => {
        localStorage.setItem(cartKey, JSON.stringify(cart));
    };

    const formatPrice = (value) => `Rs. ${Number(value).toFixed(2)}`;

    const updateCartCount = (cart) => {
        const quantity = cart.reduce((sum, item) => sum + item.quantity, 0);
        cartCountNodes.forEach((node) => {
            node.textContent = quantity;
        });
        if (cartQuantityNode) {
            cartQuantityNode.textContent = quantity;
        }
    };

    const renderCart = () => {
        const cart = readCart();
        updateCartCount(cart);

        if (!cartItemsNode || !cartTotalNode || !cartStatusNode) {
            if (checkoutItemsNode && checkoutTotalNode && checkoutQuantityNode && checkoutCartJson) {
                const totalOnly = cart.reduce((sum, item) => sum + item.price * item.quantity, 0);
                checkoutQuantityNode.textContent = cart.reduce((sum, item) => sum + item.quantity, 0);
                checkoutTotalNode.textContent = formatPrice(totalOnly);
                checkoutCartJson.value = JSON.stringify(cart);
                checkoutItemsNode.innerHTML = cart.length
                    ? cart
                          .map(
                              (item) => `
                                  <div class="checkout-item">
                                      <img src="${item.image}" alt="${item.name}">
                                      <div>
                                          <h5>${item.name}</h5>
                                          <p>${item.quantity} x ${formatPrice(item.price)}</p>
                                      </div>
                                      <strong>${formatPrice(item.price * item.quantity)}</strong>
                                  </div>
                              `
                          )
                          .join("")
                    : '<p class="auth-copy">Your cart is empty. Add items from the menu first.</p>';
            }
            return;
        }

        if (cart.length === 0) {
            cartItemsNode.innerHTML = "";
            cartTotalNode.textContent = "Rs. 0.00";
            cartStatusNode.textContent = "Choose dishes to start your order.";
            return;
        }

        const total = cart.reduce((sum, item) => sum + item.price * item.quantity, 0);
        cartTotalNode.textContent = formatPrice(total);
        cartStatusNode.textContent = "Live cart is active. Your order updates instantly as you add dishes.";
        cartItemsNode.innerHTML = cart
            .map(
                (item) => `
                    <article class="cart-item" data-cart-item="${item.name}">
                        <img src="${item.image}" alt="${item.name}">
                        <div>
                            <h5>${item.name}</h5>
                            <p>${formatPrice(item.price)} each</p>
                            <div class="cart-item-controls">
                                <button class="qty-btn" type="button" data-cart-decrease="${item.name}">-</button>
                                <span>${item.quantity}</span>
                                <button class="qty-btn" type="button" data-cart-increase="${item.name}">+</button>
                                <button class="qty-btn" type="button" data-cart-remove="${item.name}">Remove</button>
                            </div>
                        </div>
                    </article>
                `
            )
            .join("");

        if (checkoutItemsNode && checkoutTotalNode && checkoutQuantityNode && checkoutCartJson) {
            checkoutQuantityNode.textContent = cart.reduce((sum, item) => sum + item.quantity, 0);
            checkoutTotalNode.textContent = formatPrice(total);
            checkoutCartJson.value = JSON.stringify(cart);
            checkoutItemsNode.innerHTML = cart
                .map(
                    (item) => `
                        <div class="checkout-item">
                            <img src="${item.image}" alt="${item.name}">
                            <div>
                                <h5>${item.name}</h5>
                                <p>${item.quantity} x ${formatPrice(item.price)}</p>
                            </div>
                            <strong>${formatPrice(item.price * item.quantity)}</strong>
                        </div>
                    `
                )
                .join("");
        }
    };

    const addToCart = (item) => {
        const cart = readCart();
        const existing = cart.find((entry) => entry.name === item.name);
        if (existing) {
            existing.quantity += 1;
        } else {
            cart.push({ ...item, quantity: 1 });
        }
        writeCart(cart);
        renderCart();
    };

    const updateQuantity = (name, delta) => {
        const cart = readCart()
            .map((item) =>
                item.name === name ? { ...item, quantity: Math.max(0, item.quantity + delta) } : item
            )
            .filter((item) => item.quantity > 0);
        writeCart(cart);
        renderCart();
    };

    const removeFromCart = (name) => {
        const cart = readCart().filter((item) => item.name !== name);
        writeCart(cart);
        renderCart();
    };

    addToCartButtons.forEach((button) => {
        button.addEventListener("click", () => {
            addToCart({
                name: button.dataset.itemName,
                price: Number(button.dataset.itemPrice),
                image: button.dataset.itemImage,
            });
            if (cartStatusNode) {
                cartStatusNode.textContent = `${button.dataset.itemName} added to cart.`;
            }
        });
    });

    if (cartItemsNode) {
        cartItemsNode.addEventListener("click", (event) => {
            const target = event.target;
            if (!(target instanceof HTMLElement)) {
                return;
            }

            if (target.dataset.cartIncrease) {
                updateQuantity(target.dataset.cartIncrease, 1);
            }

            if (target.dataset.cartDecrease) {
                updateQuantity(target.dataset.cartDecrease, -1);
            }

            if (target.dataset.cartRemove) {
                removeFromCart(target.dataset.cartRemove);
            }
        });
    }

    if (clearCartButton) {
        clearCartButton.addEventListener("click", () => {
            writeCart([]);
            renderCart();
        });
    }

    if (checkoutForm) {
        checkoutForm.addEventListener("submit", (event) => {
            const cart = readCart();
            if (cart.length === 0) {
                event.preventDefault();
                alert("Your cart is empty. Add a few dishes before checking out.");
            }
        });
    }

    if (window.location.search.includes("paid=1")) {
        writeCart([]);
    }

    if (menuSearchInput || filterChips.length > 0) {
        let activeFilter = "all";
        const applyMenuFilters = () => {
            const query = (menuSearchInput?.value || "").trim().toLowerCase();
            deliveryCards.forEach((card) => {
                const matchesCategory =
                    activeFilter === "all" || card.dataset.category === activeFilter;
                const matchesQuery = !query || (card.dataset.search || "").includes(query);
                card.style.display = matchesCategory && matchesQuery ? "" : "none";
            });
        };

        menuSearchInput?.addEventListener("input", applyMenuFilters);
        filterChips.forEach((chip) => {
            chip.addEventListener("click", () => {
                activeFilter = chip.dataset.menuFilter || "all";
                filterChips.forEach((item) => item.classList.remove("active"));
                chip.classList.add("active");
                applyMenuFilters();
            });
        });
        applyMenuFilters();
    }

    renderCart();
});
