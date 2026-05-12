document.addEventListener('DOMContentLoaded', () => {
    // Inject Modal HTML
    const modalHTML = `
        <div id="booking-modal" class="modal-overlay">
            <div class="modal">
                <span class="modal-close" onclick="closeModal()">&times;</span>
                <h2>تأكيد الحجز 📝</h2>
                <div class="modal-product-info">
                    <p id="modal-product-name" style="font-weight: 700; font-size: 1.2rem;"></p>
                </div>
                <form id="booking-form">
                    <input type="hidden" id="booking-product-name">
                    <div class="form-group">
                        <label>اسمك يا كينج</label>
                        <input type="text" id="booking-name" placeholder="اكتب اسمك هنا" required>
                    </div>
                    <div class="form-group">
                        <label>رقم تليفونك</label>
                        <input type="tel" id="booking-phone" placeholder="عشان نكلمك نأكد الحجز" required>
                    </div>
                    <button type="submit" class="submit-btn">تأكيد الحجز الآن 🔥</button>
                </form>
            </div>
        </div>
    `;
    document.body.insertAdjacentHTML('beforeend', modalHTML);

    const bookingForm = document.getElementById('booking-form');
    if (bookingForm) {
        bookingForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const name = document.getElementById('booking-name').value;
            const phone = document.getElementById('booking-phone').value;
            const product = document.getElementById('booking-product-name').value;

            try {
                const response = await fetch('/api/order', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        name: name,
                        phone: phone,
                        product: product,
                        date: new Date().toLocaleString('en-GB')
                    })
                });

                const result = await response.json();
                closeModal();
                showToast(result.message, 'success');
                bookingForm.reset();
            } catch (error) {
                showToast('حصل مشكلة، حاول تاني يا بطل', 'error');
            }
        });
    }

    // Hide loader
    const loader = document.getElementById('loader');
    if (loader) {
        setTimeout(() => {
            loader.style.opacity = '0';
            setTimeout(() => loader.remove(), 500);
        }, 1000);
    }

    // Dynamic Product Loading
    const productsContainer = document.getElementById('products-container');
    const pageType = document.body.dataset.page;

    if (productsContainer && pageType) {
        fetchProducts(pageType);
    }

    // Contact Form Validation & Storage
    const contactForm = document.getElementById('contact-form');
    if (contactForm) {
        contactForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const name = document.getElementById('name').value;
            const email = document.getElementById('email').value;
            const message = document.getElementById('message').value;

            if (!name) return showToast('اكتب اسمك يا بطل', 'error');
            if (!email) return showToast('الإيميل مطلوب', 'error');
            if (!message) return showToast('سيب رسالتك', 'error');

            try {
                const response = await fetch('/api/contact', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        name: name,
                        email: email,
                        message: message,
                        date: new Date().toLocaleString('en-GB')
                    })
                });

                const result = await response.json();
                showToast(result.message, 'success');
                contactForm.reset();
            } catch (error) {
                showToast('حصل مشكلة في الإرسال، حاول تاني', 'error');
            }
        });
    }
});

async function fetchProducts(type) {
    try {
        const response = await fetch(`/api/${type}`);
        const data = await response.json();
        renderProducts(data);
    } catch (error) {
        console.error('Error fetching products:', error);
    }
}

function renderProducts(products) {
    const container = document.getElementById('products-container');
    if (!container) return;
    container.innerHTML = '';

    // عرض كل المنتجات (الأحدث أولاً)
    const limitedProducts = [...products].reverse();

    limitedProducts.forEach(product => {
        const card = document.createElement('div');
        card.className = 'card';
        card.innerHTML = `
            <img src="${product.image}" alt="${product.name}" loading="lazy">
            <div class="card-content">
                <h3>${product.name}</h3>
                <p class="price">${product.price.toLocaleString()} جنيه</p>
                ${product.weight ? `<p class="weight">الوزن: ${product.weight}</p>` : ''}
                <p>${product.description}</p>
                <button class="btn-card" onclick="openModal('${product.name}')">
                    ${document.body.dataset.page === 'meat' ? 'اطلب دلوقتي' : 'احجز دلوقتي'}
                </button>
            </div>
        `;
        container.appendChild(card);
    });
}

function openModal(productName) {
    document.getElementById('modal-product-name').innerText = `طلب: ${productName}`;
    document.getElementById('booking-product-name').value = productName;
    document.getElementById('booking-modal').style.display = 'flex';
}

function closeModal() {
    document.getElementById('booking-modal').style.display = 'none';
}

function showToast(message, type) {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <span style="font-size: 1.5rem;">${type === 'success' ? '✅' : '❌'}</span>
        <span>${message}</span>
    `;
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100%)';
        toast.style.transition = 'all 0.5s ease';
        setTimeout(() => toast.remove(), 500);
    }, 4000);
}
