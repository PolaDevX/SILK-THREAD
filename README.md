<div dir="rtl">
<h1> تطوير متجر ملابس إلكتروني باستخدام جانغو Django </h1>
<p>الشيفرة المصدرية الخاصة بمتجر لبيع الملابس أونلاين باستخدام جانغو Django</p>

<h2> متجر الملابس </h2>
<p>متجر إلكتروني كامل لبيع الملابس، يوفر سلة مشتريات تعتمد على الـ Sessions، ونظام أكواد خصم، وبوابتي دفع أونلاين (Stripe و PayPal)، ولوحة تحكم للإدارة لمتابعة المبيعات والطلبات.</p>

<h2>المتطلبات</h2>
<ul>
  <li>Python >= 3.9</li>
  <li>pip</li>
  <li>virtualenv (يُفضّل)</li>
</ul>

<h2> طريقة التثبيت </h2>
<ul>
  <li>نسخ المستودع <code>git clone https://github.com/your-username/your-clothing-store-repo</code></li>
  <li>الانتقال إلى المجلد <code>cd your-clothing-store-repo</code></li>
  <li>تثبيت المتطلبات <code>pip install -r requirements.txt</code></li>
  <li>تشغيل ملفات التهجير <code>python manage.py migrate</code></li>
  <li>تشغيل المشروع <code>python manage.py runserver</code></li>
</ul>

<h2>⚙️ إعداد متغيرات البيئة (.env)</h2>
<p>أنشئ ملف <code>.env</code> في جذر المشروع وأضف الآتي:</p>
<pre><code>
DEBUG=True
SECRET_KEY = your_secret_key

# Stripe
STRIPE_PUBLISHABLE_KEY = your_stripe_publishable_key
STRIPE_SECRET_KEY = your_stripe_secret_key
STRIPE_WEBHOOK_SECRET = your_stripe_webhook_secret

# PayPal
PAYPAL_MODE = sandbox
PAYPAL_CLIENT_ID = your_paypal_client_id
PAYPAL_CLIENT_SECRET = your_paypal_client_secret
PAYPAL_WEBHOOK_ID = your_paypal_webhook_id
</code></pre>

<h2> إنشاء حساب المدير (Superuser)</h2>
<p>أنشئ حسابك عبر التيرمنال مباشرة:</p>
<code>python manage.py createsuperuser</code>
<p>(ثم أدخل اسم المستخدم، البريد، وكلمة المرور - ملاحظة: لن تظهر النجوم أثناء كتابة كلمة المرور لأسباب أمنية).</p>

<h2> لوحة التحكم (Django Admin) </h2>
<p>للدخول إلى لوحة التحكم عبر الرابط <code>/admin/</code>، سجل الدخول بحساب الـ Superuser الذي أنشأته.</p>

<h2>🔗 روابط هامة</h2>
<ul>
  <li><strong>النسخة الحية (Live Demo):</strong> <a href="https://your-domain.com/" target="_blank">لا يوجد الاَن</a></li>
</ul>

<h2> الميزات الرئيسية (Features)</h2>
<ul>
  <li><strong>سلة المشتريات (Cart):</strong> إدارة السلة (إضافة، حذف، تعديل الكمية) وحفظ حالتها باستخدام الـ <strong>Sessions</strong>.</li>
  <li><strong>أكواد الخصم (Coupons):</strong> إنشاء أكواد الخصم من لوحة التحكم، وتطبيقها على السلة وحساب الإجمالي بعد الخصم تلقائياً.</li>
  <li><strong>بوابات الدفع:</strong> ربط مزدوج للدفع أونلاين باستخدام <strong>Stripe</strong> و <strong>PayPal</strong> وتحديث حالة الطلب تلقائياً بعد نجاح الدفع.</li>
  <li><strong>لوحة تحكم وتقارير:</strong> داشبورد للإدارة ومتابعة المبيعات والطلبات.</li>
</ul>

<h2>بنية المشروع والتطبيقات الأساسية</h2>
<ul>
  <li><code>core/</code>: التطبيق الرئيسي للصفحات العامة.</li>
  <li><code>products/</code>: إدارة المنتجات والتصنيفات.</li>
  <li><code>cart/</code>: سلة المشتريات المعتمدة على الـ Sessions.</li>
  <li><code>coupons/</code>: إدارة أكواد الخصم وتطبيقها على السلة.</li>
  <li><code>orders/</code>: إدارة الطلبات وحالاتها.</li>
  <li><code>payments/</code>: معالجة المدفوعات (Stripe و PayPal) والـ Webhooks.</li>
  <li><code>dashboard/</code>: لوحة التحكم والتقارير ومتابعة المبيعات.</li>
</ul>

<h2>🏷️ إدارة أكواد الخصم</h2>
<ul>
  <li><strong>إنشاء كود جديد:</strong> من لوحة التحكم <code>/admin/</code> افتح قسم <strong>Coupons</strong> وأضف كوداً جديداً.</li>
  <li><strong>استخدام الكود:</strong> يدخل العميل الكود في صفحة السلة قبل إتمام الدفع، ويُحتسب الخصم على إجمالي الطلب.</li>
</ul>

<h2><img src="https://cdn.simpleicons.org/stripe/635BFF" width="28" height="28" alt="Stripe"> إعداد Webhook الخاص بـ Stripe</h2>
<ul>
  <li><strong>محلياً:</strong> استخدم أداة Stripe CLI لتوجيه الأحداث:
    <code>stripe listen --forward-to localhost:8000/payments/stripe/webhook/</code>
    وخذ كود الـ secret (الذي يبدأ بـ <code>whsec_...</code>) وضعه في متغير <code>STRIPE_WEBHOOK_SECRET</code>.
  </li>
  <li><strong>على الإنتاج:</strong> اربط رابط الـ Webhook الخاص بموقعك المنشور بلوحة تحكم Stripe مع تفعيل الحدث <code>checkout.session.completed</code>.</li>
</ul>

<h2><img src="https://cdn.simpleicons.org/paypal/00457C" width="28" height="28" alt="PayPal"> إعداد Webhook الخاص بـ PayPal</h2>
<ul>
  <li><strong>محلياً:</strong> PayPal لا يستطيع الوصول إلى <code>localhost</code>، لذا استخدم أداة مثل ngrok لإنشاء رابط عام:
    <code>ngrok http 8000</code>
  </li>
  <li><strong>إنشاء الـ Webhook:</strong> من لوحة <strong>PayPal Developer</strong> أضف الرابط <code>https://your-domain.com/payments/paypal/webhook/</code> وفعّل الحدث <code>PAYMENT.CAPTURE.COMPLETED</code>، ثم ضع الـ Webhook ID في متغير <code>PAYPAL_WEBHOOK_ID</code>.</li>
  <li><strong>الوضع التجريبي:</strong> اترك <code>PAYPAL_MODE = sandbox</code> أثناء التطوير، وغيّرها إلى <code>live</code> عند النشر.</li>
</ul>
</div>
