from flask import Flask, render_template
from flask import Flask, render_template, request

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

# 影城介紹（Theater）
@app.route("/theater")
def theater():
    theaters = [
        {
            "name": "台北信義威力影城",
            "img": "theater_xinyi.jpg",
            "address": "台北市信義區松壽路20號",
            "tel": "(02) 8780-5566"
        },
        {
            "name": "台北京站威力影城",
            "img": "theater_qsquare.jpg",
            "address": "台北市大同區市民大道一段209號5樓",
            "tel": "(02) 2552-5511"
        },
        {
            "name": "台北南港 LaLaport 威力影城",
            "img": "theater_nangang.jpg",
            "address": "台北市南港區經貿二路131號5樓",
            "tel": "(02) 2785-1688"
        },
        {
            "name": "台北西門威力影城",
            "img": "theater_ximen.jpg",
            "address": "台北市萬華區漢中街52號8樓",
            "tel": "(02) 2312-3232"
        },
    ]
    return render_template("theater.html", theaters=theaters)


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
    theater = request.args.get("theater", "")
    movie = request.args.get("movie", "")
    date = request.args.get("date", "")
    time = request.args.get("time", "")

    return render_template(
        "booking/select.html",
        theater=theater,
        movie=movie,
        date=date,
        time=time
    )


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