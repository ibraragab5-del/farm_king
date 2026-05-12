from flask import Flask, render_template, jsonify, request
import json
import os

app = Flask(__name__)
app.secret_key = 'king_farms_secret_key_123' # مفتاح تشفير الجلسة

# Helper to read data
def read_json(filename):
    path = os.path.join('data', filename)
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []
    
def write_json(filename, data):
    path = os.path.join('data', filename)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# Helper to save order
def save_order(order):
    orders = []
    if os.path.exists('db.json'):
        with open('db.json', 'r', encoding='utf-8') as f:
            try:
                orders = json.load(f)
            except:
                orders = []
    
    orders.append(order)
    with open('db.json', 'w', encoding='utf-8') as f:
        json.dump(orders, f, ensure_ascii=False, indent=4)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/cattle')
def cattle_page():
    return render_template('cattle.html')

@app.route('/meat')
def meat_page():
    return render_template('meat.html')

@app.route('/poultry')
def poultry_page():
    return render_template('poultry.html')

@app.route('/sheep')
def sheep_page():
    return render_template('sheep.html')

@app.route('/contact')
def contact_page():
    return render_template('contact.html')

@app.route('/about')
def about_page():
    return render_template('about.html')

from flask import session, redirect, url_for
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = 'static/images'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/admin')
def admin_page():
    if not session.get('logged_in'):
        return redirect(url_for('login_page'))
    return render_template('admin.html')

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/api/login', methods=['POST'])
def login_api():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if username == 'admin' and password == 'king123':
        session['logged_in'] = True
        return jsonify({"status": "success", "message": "أهلاً بك يا كينج! جاري الدخول..."})
    else:
        return jsonify({"status": "error", "message": "البيانات غلط يا بطل، حاول تاني"}), 401

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('index'))

# API Endpoints
@app.route('/api/cattle')
def get_cattle():
    return jsonify(read_json('cattle.json'))

@app.route('/api/meat')
def get_meat():
    return jsonify(read_json('meat.json'))

@app.route('/api/poultry')
def get_poultry():
    return jsonify(read_json('poultry.json'))

@app.route('/api/sheep')
def get_sheep():
    return jsonify(read_json('sheep.json'))

@app.route('/api/order', methods=['POST'])
def place_order():
    data = request.json
    save_order(data)
    return jsonify({"status": "success", "message": "تم تسجيل طلبك 🔥 وهنتواصل معاك قريب"})

@app.route('/api/contact', methods=['POST'])
def save_contact():
    data = request.json
    messages = []
    if os.path.exists('messages.json'):
        with open('messages.json', 'r', encoding='utf-8') as f:
            try:
                messages = json.load(f)
            except:
                messages = []
    
    messages.append(data)
    with open('messages.json', 'w', encoding='utf-8') as f:
        json.dump(messages, f, ensure_ascii=False, indent=4)
        
    return jsonify({"status": "success", "message": "تم إرسال رسالتك بنجاح! شكراً ليك يا كينج 👑"})

@app.route('/api/admin/upload', methods=['POST'])
def upload_image():
    if 'image' not in request.files:
        return jsonify({"status": "error", "message": "مفيش صورة ترفعت"}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({"status": "error", "message": "مفيش ملف مختار"}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Ensure filename is unique by adding timestamp or similar if needed, 
        # but for now secure_filename is fine.
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        return jsonify({
            "status": "success", 
            "message": "تم رفع الصورة بنجاح", 
            "url": f"/static/images/{filename}"
        })
    
    return jsonify({"status": "error", "message": "نوع الملف غير مدعوم"}), 400

@app.route('/api/admin/delete', methods=['POST'])
def delete_product():
    data = request.json
    category = data.get('category')
    product_id = data.get('id')
    
    filename = f"{category}.json"
    products = read_json(filename)
    
    new_products = [p for p in products if p.get('id') != product_id]
    write_json(filename, new_products)
    
    return jsonify({"status": "success", "message": "تم مسح المنتج بنجاح"})

@app.route('/api/admin/add', methods=['POST'])
def add_product():
    data = request.json
    category = data.get('category')
    new_product = data.get('product')
    
    filename = f"{category}.json"
    products = read_json(filename)
    
    # Generate new ID
    new_id = 1
    if products:
        new_id = max(p.get('id', 0) for p in products) + 1
    
    new_product['id'] = new_id
    products.append(new_product)
    
    write_json(filename, products)
    
    return jsonify({"status": "success", "message": "تم إضافة المنتج الجديد بنجاح يا كينج"})

if __name__ == '__main__':
    app.run(debug=True)
