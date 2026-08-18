const notyf = new Notyf({
    duration: 3000,
    position: {
        x: 'right',
        y: 'bottom',   
    },
    types: [
        {
            type: 'success',
            background: '#0d6efd', 
            dismissible: true
        }
    ]
});

async function cartAdd(url) {
    try {
        const { data } = await axios.get(url);

        if (data.message) {
            notyf.success(data.message);
        }

        const cartCount = document.getElementById('cart-items-count');
        if (cartCount && data.items_count !== undefined) {
            cartCount.innerText = data.items_count;
        }
    } catch (error) {
        console.error("Error adding product:", error);
    }
}

async function cartRemove(url) {
    try {
        await axios.get(url);
        location.reload();
    } catch (error) {
        console.error("Error removing item:", error);
    }
}

// 2. تحديث الدالة
async function cartUpdate(e) {
    const url = e.dataset.url;
    const action = e.dataset.action;

    try {
        const { data } = await axios.get(url, {
            params: {
                action: action
            }
        });

        console.log(data);
        location.reload();

    } catch (error) {
        console.error(error.response?.data || error);
    }
}

function switchPaymentMethod(type, content){
    const stripeCard = document.getElementById('stripe-card');
    const stripePaymentElement = document.getElementById('payment-element');
    const paypalCard = document.getElementById('paypal-card');
    if (type === 'stripe') {
        paypalCard.style.display = 'none'
        stripeCard.style.display = 'block'
        paypalCard.innerHTML = ''
    } else {
        stripeCard.style.display = 'none'
        paypalCard.style.display = 'block'
        stripePaymentElement.innerHTML = ''
        paypalCard.innerHTML = content
    }
}

async function createPaypalSession() {
    try {
        const form = document.getElementById('form-user-info');
        const formData = new FormData(form);
        const { data } = await axios.post("/checkout/paypal", formData);
        switchPaymentMethod('paypal', data)
    } catch (e) {
        notyf.error(e.response.data.message);
    }
}