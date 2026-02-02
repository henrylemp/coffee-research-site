from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
import os

app = Flask(__name__)
app.secret_key = "dev-secret-key"  # đổi nếu deploy thật

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "coffee_research.db")

app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DB_PATH}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# =========================
# Models
# =========================
class Brand(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    tagline = db.Column(db.String(200), nullable=True)
    description = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f"<Brand {self.name}>"


class SampleProduct(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    category = db.Column(db.String(80), nullable=True)  # e.g. "Coffee", "Tea", "Signature"
    price_range = db.Column(db.String(80), nullable=True)  # e.g. "35k-59k"
    note = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f"<SampleProduct {self.name}>"


class Ingredient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    brand_id = db.Column(db.Integer, db.ForeignKey("brand.id"), nullable=False)
    name = db.Column(db.String(160), nullable=False)  # e.g. "Arabica beans", "Oat milk"
    origin = db.Column(db.String(160), nullable=True)  # e.g. "Đà Lạt", "Colombia"
    quality_note = db.Column(db.String(200), nullable=True)

    brand = db.relationship("Brand", backref=db.backref("ingredients", lazy=True))

    def __repr__(self):
        return f"<Ingredient {self.name} ({self.brand.name})>"


# =========================
# Seed data (demo)
# =========================
def seed_demo_data():
    if Brand.query.count() > 0:
        return

    brands = [
        Brand(
            name="Highlands Coffee",
            tagline="Chuỗi phổ biến - vị Việt",
            description="Gợi ý nội dung nghiên cứu: menu đại chúng, vị dễ uống, phủ điểm bán rộng.",
        ),
        Brand(
            name="Chagee",
            tagline="Trà sữa/tea trend - trải nghiệm trẻ",
            description="Gợi ý nghiên cứu: sản phẩm bắt trend, đa nền tảng truyền thông, chiến dịch viral.",
        ),
        Brand(
            name="Katinat",
            tagline="Không gian chụp ảnh - trải nghiệm",
            description="Gợi ý nghiên cứu: concept không gian, điểm check-in, tối ưu trải nghiệm tại cửa hàng.",
        ),
        Brand(
            name="The Coffee House",
            tagline="Không gian - dịch vụ - chuỗi cung ứng",
            description="Gợi ý nghiên cứu: tiêu chuẩn vận hành, chất lượng dịch vụ, tối ưu chuỗi cung ứng.",
        ),
    ]
    db.session.add_all(brands)
    db.session.commit()

    samples = [
        SampleProduct(name="Latte (Hàng mẫu)", category="Coffee", price_range="45k-65k", note="Dùng để so sánh vị và giá."),
        SampleProduct(name="Cold Brew (Hàng mẫu)", category="Coffee", price_range="49k-69k", note="Phù hợp nghiên cứu xu hướng đồ uống lạnh."),
        SampleProduct(name="Trà trái cây (Hàng mẫu)", category="Tea", price_range="39k-59k", note="Dễ bắt trend, phù hợp truyền thông đa nền tảng."),
    ]
    db.session.add_all(samples)
    db.session.commit()

    # Map brand name -> id
    brand_map = {b.name: b.id for b in Brand.query.all()}

    ingredients = [
        Ingredient(brand_id=brand_map["Highlands Coffee"], name="Hạt robusta blend", origin="Việt Nam", quality_note="Đậm, hợp khẩu vị đại chúng"),
        Ingredient(brand_id=brand_map["Highlands Coffee"], name="Sữa đặc", origin="Nội địa", quality_note="Tạo vị ngọt béo đặc trưng"),
        Ingredient(brand_id=brand_map["Chagee"], name="Lá trà oolong", origin="(tuỳ nghiên cứu)", quality_note="Hương trà rõ, hợp trend tea"),
        Ingredient(brand_id=brand_map["Chagee"], name="Sữa tươi/kem sữa", origin="(tuỳ nghiên cứu)", quality_note="Tạo kết cấu mượt"),
        Ingredient(brand_id=brand_map["Katinat"], name="Syrup trái cây", origin="(tuỳ nghiên cứu)", quality_note="Hợp đồ uống màu sắc"),
        Ingredient(brand_id=brand_map["The Coffee House"], name="Hạt arabica", origin="(tuỳ nghiên cứu)", quality_note="Tập trung chất lượng & chuẩn hoá"),
    ]
    db.session.add_all(ingredients)
    db.session.commit()


# =========================
# Routes
# =========================
@app.route("/")
def index():
    brand_count = Brand.query.count()
    sample_count = SampleProduct.query.count()
    ingredient_count = Ingredient.query.count()

    summary = {
        "brand_count": brand_count,
        "sample_count": sample_count,
        "ingredient_count": ingredient_count,
    }
    return render_template("index.html", summary=summary)


@app.route("/brands")
def brands():
    items = Brand.query.order_by(func.lower(Brand.name)).all()
    return render_template("brands.html", brands=items)


@app.route("/samples")
def samples():
    items = SampleProduct.query.order_by(func.lower(SampleProduct.name)).all()
    return render_template("samples.html", samples=items)


@app.route("/ingredients")
def ingredients():
    brand_id = request.args.get("brand_id", type=int)
    brands = Brand.query.order_by(func.lower(Brand.name)).all()

    q = Ingredient.query.join(Brand).order_by(func.lower(Brand.name), func.lower(Ingredient.name))
    if brand_id:
        q = q.filter(Ingredient.brand_id == brand_id)

    items = q.all()
    selected_brand = Brand.query.get(brand_id) if brand_id else None
    return render_template(
        "ingredients.html",
        ingredients=items,
        brands=brands,
        selected_brand=selected_brand,
    )


@app.route("/insights/<slug>")
def insight(slug: str):
    pages = {
        "trends": {
            "title": "Xu hướng thị trường",
            "bullets": [
                "Đa nền tảng truyền thông: TikTok/Instagram/Facebook – nội dung ngắn, bắt mắt, dễ share.",
                "Sản phẩm bắt trend: đồ uống theo mùa, vị mới, topping mới, limited menu.",
                "Sự kiện: mini event tại cửa hàng, collab KOL/KOC, workshop/đêm nhạc.",
            ],
        },
        "business-models": {
            "title": "Mô hình kinh doanh thành công",
            "bullets": [
                "Không gian: phân khu học/làm việc, ổ cắm, ánh sáng, âm thanh.",
                "Dịch vụ: quy trình order nhanh, training nhân viên, chăm sóc khách hàng.",
                "Chuỗi cung ứng: tiêu chuẩn nguyên liệu, kiểm soát chất lượng, tối ưu tồn kho.",
            ],
        },
        "consumer-behavior": {
            "title": "Hành vi tiêu dùng khách hàng",
            "bullets": [
                "Yếu tố ảnh hưởng: vị, giá, khoảng cách, không gian, thái độ phục vụ, tốc độ ra món.",
                "Tình huống sử dụng: học bài/làm việc, gặp bạn, take-away, hẹn hò, check-in.",
                "Nhạy cảm giá: combo/ưu đãi giờ thấp điểm, thẻ thành viên, tích điểm.",
            ],
        },
    }

    data = pages.get(slug)
    if not data:
        return redirect(url_for("index"))

    return render_template("insight.html", title=data["title"], bullets=data["bullets"])


# =========================
# Simple add forms (optional)
# =========================
@app.route("/add/brand", methods=["GET", "POST"])
def add_brand():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        tagline = request.form.get("tagline", "").strip()
        description = request.form.get("description", "").strip()

        if not name:
            flash("Brand name không được để trống.", "danger")
            return redirect(url_for("add_brand"))

        exists = Brand.query.filter(func.lower(Brand.name) == name.lower()).first()
        if exists:
            flash("Brand này đã tồn tại.", "warning")
            return redirect(url_for("brands"))

        db.session.add(Brand(name=name, tagline=tagline or None, description=description or None))
        db.session.commit()
        flash("Đã thêm brand.", "success")
        return redirect(url_for("brands"))

    fields = [
        {"name": "name", "label": "Brand name", "type": "text", "placeholder": "VD: Highlands Coffee"},
        {"name": "tagline", "label": "Tagline", "type": "text", "placeholder": "VD: Chuỗi phổ biến - vị Việt"},
        {"name": "description", "label": "Mô tả", "type": "textarea", "placeholder": "Ghi chú nghiên cứu..."},
    ]
    return render_template("form.html", title="Thêm Brand", fields=fields, action=url_for("add_brand"))


@app.route("/add/sample", methods=["GET", "POST"])
def add_sample():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        price_range = request.form.get("price_range", "").strip()
        note = request.form.get("note", "").strip()

        if not name:
            flash("Tên hàng mẫu không được để trống.", "danger")
            return redirect(url_for("add_sample"))

        db.session.add(
            SampleProduct(
                name=name,
                category=category or None,
                price_range=price_range or None,
                note=note or None,
            )
        )
        db.session.commit()
        flash("Đã thêm hàng mẫu.", "success")
        return redirect(url_for("samples"))

    fields = [
        {"name": "name", "label": "Tên hàng mẫu", "type": "text", "placeholder": "VD: Latte (Hàng mẫu)"},
        {"name": "category", "label": "Category", "type": "text", "placeholder": "VD: Coffee / Tea"},
        {"name": "price_range", "label": "Giá (khoảng)", "type": "text", "placeholder": "VD: 45k-65k"},
        {"name": "note", "label": "Ghi chú", "type": "textarea", "placeholder": "Mục tiêu so sánh / insight..."},
    ]
    return render_template("form.html", title="Thêm Hàng mẫu", fields=fields, action=url_for("add_sample"))


@app.route("/add/ingredient", methods=["GET", "POST"])
def add_ingredient():
    brands = Brand.query.order_by(func.lower(Brand.name)).all()

    if request.method == "POST":
        brand_id = request.form.get("brand_id", type=int)
        name = request.form.get("name", "").strip()
        origin = request.form.get("origin", "").strip()
        quality_note = request.form.get("quality_note", "").strip()

        if not brand_id:
            flash("Vui lòng chọn brand.", "danger")
            return redirect(url_for("add_ingredient"))
        if not name:
            flash("Tên nguyên liệu không được để trống.", "danger")
            return redirect(url_for("add_ingredient"))

        db.session.add(
            Ingredient(
                brand_id=brand_id,
                name=name,
                origin=origin or None,
                quality_note=quality_note or None,
            )
        )
        db.session.commit()
        flash("Đã thêm nguyên liệu.", "success")
        return redirect(url_for("ingredients", brand_id=brand_id))

    # fields special: dropdown
    fields = [
        {"name": "brand_id", "label": "Brand", "type": "select", "options": [(b.id, b.name) for b in brands]},
        {"name": "name", "label": "Tên nguyên liệu", "type": "text", "placeholder": "VD: Arabica beans"},
        {"name": "origin", "label": "Nguồn gốc", "type": "text", "placeholder": "VD: Đà Lạt / Colombia"},
        {"name": "quality_note", "label": "Ghi chú chất lượng", "type": "text", "placeholder": "VD: Hương thơm, đậm/nhẹ..."},
    ]
    return render_template("form.html", title="Thêm Nguyên liệu", fields=fields, action=url_for("add_ingredient"))


# =========================
# Main
# =========================
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        seed_demo_data()

    app.run(debug=True, host="127.0.0.1", port=5000)
