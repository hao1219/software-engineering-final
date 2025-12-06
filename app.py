from flask import Flask, render_template

app = Flask(__name__)


# 首頁
@app.route("/")
def index():
    return render_template("index.html")


# 4.1 會員系統
@app.route("/login")
def login():
    return render_template("auth/login.html")


@app.route("/register")
def register():
    return render_template("auth/register.html")


@app.route("/forgot")
def forgot():
    return render_template("auth/forgot_password.html")


@app.route("/member")
def member_profile():
    return render_template("member/profile.html")


# 4.2 電影展示
@app.route("/movies")
def movie_list():
    return render_template("movies/list.html")


@app.route("/movies/<int:movie_id>")
def movie_detail(movie_id):
    # 目前先只傳 movie_id，之後可以改成查資料庫
    return render_template("movies/detail.html", movie_id=movie_id)


# 4.3 訂票系統
@app.route("/booking/select")
def booking_select():
    return render_template("booking/select.html")


@app.route("/booking/ticket")
def booking_ticket():
    return render_template("booking/ticket.html")


@app.route("/booking/seat")
def booking_seat():
    return render_template("booking/seat.html")


@app.route("/booking/payment")
def booking_payment():
    return render_template("booking/payment.html")


@app.route("/booking/confirm")
def booking_confirm():
    return render_template("booking/confirm.html")


# 4.4 訂票記錄
@app.route("/orders")
def order_list():
    return render_template("orders/list.html")


@app.route("/orders/<int:order_id>")
def order_detail(order_id):
    return render_template("orders/detail.html", order_id=order_id)


if __name__ == "__main__":
    app.run(debug=True)