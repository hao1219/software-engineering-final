
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash
from database import get_all_members, delete_member, update_member, get_db_connection
import re
import database


app = Flask(__name__)
app.secret_key = "yoursecret"

# 啟動伺服器時建立資料庫
database.init_db()
# 創建示例訂單（僅在沒有訂單時創建）
database.create_sample_orders()

# 首頁
@app.route("/")
def index():
    return render_template("index.html", movies=MOVIES)


# 4.1 會員系統
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip()
        password = request.form["password"]
        
        # 驗證使用者
        user = database.get_user_by_email_password(email, password)
        if user:
            # 登入成功，設定 session
            session["user_id"] = user["id"]
            session["user_email"] = user["email"]
            flash("登入成功！", "success")
            return redirect(url_for("index"))
        else:
            flash("電子郵件或密碼錯誤", "error")
            return render_template("auth/login.html")
    
    return render_template("auth/login.html")


# 登出
@app.route("/logout")
def logout():
    session.clear()
    flash("已成功登出", "success")
    return redirect(url_for("index"))


# -----------------------
# 註冊頁面（GET + POST）
# -----------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["username"].strip()
        email = request.form["email"].strip()
        phone = request.form["phone"].strip()
        birthday = request.form["birthday"].strip()
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        # ========= 後端驗證 =========

        # 信箱格式
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            return render_template("auth/register.html", error="Email 格式錯誤")

        # 手機格式
        if not re.match(r"^09\d{8}$", phone):
            return render_template("auth/register.html", error="手機格式錯誤（09xxxxxxxx）")

        # 密碼一致
        if password != confirm_password:
            return render_template("auth/register.html", error="兩次密碼不相符")

        # Email 已存在
        if database.email_exists(email):
            return render_template("auth/register.html", error="此 Email 已註冊")

        # ========= 寫入資料庫 =========
        database.register_user(
            name, email, phone, birthday, password
        )

        # ========= 自動登入（寫入 session） =========
        session["user"] = email

        return redirect("/")

    return render_template("auth/register.html")


@app.route("/forgot")
def forgot():
    return render_template("auth/forgot_password.html")


@app.route("/member", methods=["GET", "POST"])
def member_profile():
    # 檢查是否已登入
    if "user_id" not in session:
        flash("請先登入", "error")
        return redirect(url_for("login"))
    
    user_id = session["user_id"]
    
    if request.method == "POST":
        # 處理資料更新
        username = request.form["username"].strip()
        email = request.form["email"].strip()
        phone = request.form["phone"].strip()
        birthday = request.form["birthday"]
        
        # 取得目前使用者資料
        current_user = database.get_member_by_id(user_id)
        if not current_user:
            flash("使用者不存在", "error")
            return redirect(url_for("login"))
        
        # 更新資料
        success = database.update_member(
            user_id, username, email, phone, birthday, current_user["password"]
        )
        
        if success:
            # 更新 session 中的 email (如果有修改)
            session["user_email"] = email
            flash("資料更新成功！", "success")
        else:
            flash("Email 已被其他使用者使用", "error")
    
    # 取得使用者資料
    user = database.get_member_by_id(user_id)
    if not user:
        flash("使用者不存在", "error")
        return redirect(url_for("login"))
    
    return render_template("member/profile.html", user=user)

# 影城介紹（Theater）
@app.route("/theater")
def theater():
    theaters = [
        # ─── 雙北 ───
        {
            "name": "台北信義威力影城",
            "img": "theater_xinyi.jpg",
            "address": "台北市信義區松壽路20號",
            "tel": "(02) 8780-5566"
        },
        {
            "name": "台北京站威力影城",
            "img": "theater_qsquare.jpg",
            "address": "台北市大同區市民大道一段209號5樓（Q square 京站時尚廣場）",
            "tel": "(02) 2552-5511"
        },
        {
            "name": "台北南港 LaLaport 威力影城",
            "img": "theater_nangang.jpg",
            "address": "台北市南港區經貿二路131號5樓（南港 LaLaport 購物中心）",
            "tel": "(02) 2785-1688"
        },
        {
            "name": "台北西門威力影城",
            "img": "theater_ximen.jpg",
            "address": "台北市萬華區漢中街52號8樓",
            "tel": "(02) 2312-3232"
        },
        {
            "name": "新店裕隆城威力影城",
            "img": "theater_yulon.jpg",
            "address": "新北市新店區中興路三段70號7樓（裕隆城）",
            "tel": "(02) 8911-5221"
        },
        {
            "name": "板橋大遠百威力影城",
            "img": "theater_banciao.jpg",
            "address": "新北市板橋區新站路28號10樓（Mega City 板橋大遠百）",
            "tel": "(02) 7738-6608"
        },
        {
            "name": "中和環球威力影城",
            "img": "theater_zhonghe.jpg",
            "address": "新北市中和區中山路三段122號4樓（Global Mall 環球中和）",
            "tel": "(02) 8226-6063"
        },
        {
            "name": "林口 MITSUI OUTLET PARK 威力影城",
            "img": "theater_linkou.jpg",
            "address": "新北市林口區文化三路一段356號3樓（MITSUI OUTLET PARK 林口）",
            "tel": "(02) 2606-8099"
        },

        # ─── 桃竹苗 ───
        {
            "name": "桃園統領威力影城",
            "img": "theater_taoyuan_tonlin.jpg",
            "address": "桃園市桃園區中正路61號9樓（統領廣場 TONLIN PLAZA）",
            "tel": "(03) 333-3232"
        },
        {
            "name": "桃園桃知道威力影城",
            "img": "theater_taoyuan_geleven.jpg",
            "address": "桃園市桃園區南平路301號4樓（桃知道 GELEVEN PLAZA）",
            "tel": "(03) 317-5353"
        },
        {
            "name": "新竹大遠百威力影城",
            "img": "theater_hsinchu_fe21.jpg",
            "address": "新竹市西大路323號8樓（新竹大遠百）",
            "tel": "(03) 524-1166"
        },
        {
            "name": "新竹巨城威力影城",
            "img": "theater_hsinchu_bigcity.jpg",
            "address": "新竹市民權路176號4樓之3（Big City 遠東巨城購物中心）",
            "tel": "(03) 534-6999"
        },
        {
            "name": "頭份尚順威力影城",
            "img": "theater_toufen.jpg",
            "address": "苗栗縣頭份市育樂街8號7樓（尚順購物中心）",
            "tel": "(037) 686-866"
        },

        # ─── 中部 ───
        {
            "name": "台中大遠百威力影城",
            "img": "theater_taichung_topcity.jpg",
            "address": "台中市西屯區臺灣大道三段251號13樓（Top City 台中大遠百）",
            "tel": "(04) 2258-8511"
        },
        {
            "name": "台中大魯閣新時代威力影城",
            "img": "theater_taichung_taroko.jpg",
            "address": "台中市東區復興路四段186號4樓（台中大魯閣新時代購物中心）",
            "tel": "(04) 2228-0388"
        },

        # ─── 南部 ───
        {
            "name": "台南大遠百威力影城",
            "img": "theater_tainan_fe21.jpg",
            "address": "台南市中西區公園路60號6樓（台南大遠百公園店）",
            "tel": "(06) 600-5566"
        },
        {
            "name": "台南 FOCUS 威力影城",
            "img": "theater_tainan_focus.jpg",
            "address": "台南市中西區中山路166號11樓（Focus 時尚流行館）",
            "tel": "(06) 222-3566"
        },
        {
            "name": "台南南紡威力影城",
            "img": "theater_tainan_tsmall.jpg",
            "address": "台南市東區中華東路一段366號5樓、以及中華東路一段358號B1樓（南紡購物中心）",
            "tel": "(06) 237-2255"
        },
        {
            "name": "高雄大遠百威力影城",
            "img": "theater_kaohsiung_fe21.jpg",
            "address": "高雄市苓雅區三多四路21號13樓（高雄大遠百購物中心）",
            "tel": "(07) 334-5566"
        },

        # ─── 東部 ───
        {
            "name": "花蓮新天堂樂園威力影城",
            "img": "theater_hualien_paradiso.jpg",
            "address": "花蓮縣吉安鄉南濱路一段503號3樓（花蓮新天堂樂園購物商場）",
            "tel": "(03) 842-1133"
        },
    ]

    return render_template("theater.html", theaters=theaters)


# 4.2 電影展示
@app.route("/movies")
def movie_list():
    hot_movies = [m for m in MOVIES if m["status"] == "now"]
    coming_movies = [m for m in MOVIES if m["status"] == "coming"]
    return render_template(
        "movies/list.html",
        hot_movies=hot_movies,
        coming_movies=coming_movies,
    )
MOVIES = [
    {
        "id": 1,
        "title": "阿凡達：火與燼",
        "title_en": "AVATAR FIRE AND ASH",
        "release_date": "2025-12-17",
        "status": "now",
        "runtime": 165,
        "director": "James Cameron",
        "cast": "Sam Worthington, Zoe Saldaña",
        "genre": "動作 / 科幻",
        "description": "潘朵拉星球再度陷入危機，傑克一家必須面對新的敵人與古老的力量。",
        "poster_url": "/static/img/movie_avatar.jpg",
        "trailer_url": "https://www.youtube.com/embed/7-rGhVNwULA",
        "tags": ["數位", "3D 數位", "IMAX 3D", "GC 3D 數位"],
        "ribbon": "即將開賣",
    },
    {
        "id": 2,
        "title": "動物方城市 2",
        "title_en": "ZOOTOPIA 2",
        "release_date": "2025-11-26",
        "status": "now",
        "runtime": 110,
        "director": "Byron Howard",
        "cast": "Ginnifer Goodwin, Jason Bateman",
        "genre": "動畫 / 喜劇",
        "description": "茱蒂與尼克遇上全新案件，動物城再度陷入一連串不可思議的事件。",
        "poster_url": "/static/img/movie_zootopia2.jpg",
        "trailer_url": "https://www.youtube.com/embed/hjcMMIPRlTY",
        "tags": ["數位", "3D 數位", "IMAX", "4DX 3D"],
        "ribbon": "全版本",
    },
    {
        "id": 3,
        "title": "魔法壞女巫：第二部",
        "title_en": "WICKED FOR GOOD",
        "release_date": "2025-11-19",
        "status": "now",
        "runtime": 145,
        "director": "Jon M. Chu",
        "cast": "Cynthia Erivo, Ariana Grande",
        "genre": "歌舞 / 奇幻",
        "description": "翡翠城的命運即將改寫，兩位女巫之間的羈絆將迎來最終考驗。",
        "poster_url": "/static/img/movie_wicked2.jpg",
        "trailer_url": "https://www.youtube.com/embed/oJMTgaIce58",
        "tags": ["數位", "A+", "TITAN"],
        "ribbon": "全版本",
    },
    {
        "id": 4,
        "title": "出神入化 3",
        "title_en": "NOW YOU SEE ME 3",
        "release_date": "2025-11-14",
        "status": "now",
        "runtime": 128,
        "director": "Jon M. Chu",
        "cast": "Jesse Eisenberg, Woody Harrelson",
        "genre": "犯罪 / 驚悚",
        "description": "四騎士回歸，再次以魔術對抗更龐大的陰謀與神秘對手。",
        "poster_url": "/static/img/movie_nysm3.jpg",
        "trailer_url": "https://www.youtube.com/embed/lzgp8IQK4_M",
        "tags": ["數位", "GC 數位"],
        "ribbon": "票房冠軍",
    },
    {
        "id": 5,
        "title": "劇場版 咒術迴戰：澀谷事變",
        "title_en": "JUJUTSU KAISEN: SHIBUYA INCIDENT",
        "release_date": "2025-11-14",
        "status": "now",
        "runtime": 130,
        "director": "Sunghoo Park",
        "cast": "榎木淳彌, 中村悠一",
        "genre": "動畫 / 動作",
        "description": "咒術師與咒靈在澀谷全面開戰，五條悟與虎杖悠仁面臨史上最危急的一夜。",
        "poster_url": "/static/img/movie_jujutsu.jpg",
        "trailer_url": "https://www.youtube.com/embed/Y1MEy7Z_RAU",
        "tags": ["數位", "4DX"],
        "ribbon": "票房前五",
    },
        {
        "id": 6,
        "title": "終極戰士：殺戮星球",
        "title_en": "PREDATOR BADLANDS",
        "release_date": "2025-11-06",
        "status": "now",
        "runtime": 125,
        "director": "Dan Trachtenberg",
        "cast": "Amber Midthunder, Dakota Beavers",
        "genre": "動作 / 科幻",
        "description": "獵食者再度降臨荒漠星球，戰火全面升級，生存規則重置。",
        "poster_url": "/static/img/movie_predator.jpg",
        "trailer_url": "https://www.youtube.com/embed/iJE5eCkt4Aw",
        "tags": ["數位"],
        "ribbon": "票房前五"
    },
    {
        "id": 7,
        "title": "大濛",
        "title_en": "A FOGGY TALE",
        "release_date": "2025-11-27",
        "status": "now",
        "runtime": 118,
        "director": "許鞍華",
        "cast": "張震, 桂綸鎂",
        "genre": "劇情",
        "description": "在迷霧深鎖的北方小鎮，一對戀人面臨無法回頭的命運交匯。",
        "poster_url": "/static/img/movie_foggy.jpg",
        "trailer_url": "https://www.youtube.com/embed/5DFYU-LT1V0",
        "tags": ["數位", "A+", "TITAN"],
        "ribbon": "票房前五"
    },
    {
        "id": 8,
        "title": "劇場版『鏈鋸人 蕾澤篇』",
        "title_en": "CHAINSAW MAN THE MOVIE REZE ARC",
        "release_date": "2025-09-24",
        "status": "now",
        "runtime": 102,
        "director": "中山竜",
        "cast": "戸谷菊之介, 井上麻里奈",
        "genre": "動畫 / 動作",
        "description": "蕾澤登場，愛與殺戮交織，地獄之門再度開啟。",
        "poster_url": "/static/img/movie_chainsaw.jpg",
        "trailer_url": "https://www.youtube.com/embed/ttUwLaUr-a0",
        "tags": ["數位"],
        "ribbon": "票房前五"
    },
    {
        "id": 9,
        "title": "TOMORROW X TOGETHER VR CONCERT HEART ATTACK",
        "title_en": "TOMORROW X TOGETHER VR CONCERT HEART ATTACK",
        "release_date": "2025-10-31",
        "status": "now",
        "runtime": 95,
        "director": "HYBE STUDIO",
        "cast": "TXT (SOOBIN, YEONJUN, BEOMGYU, TAEHYUN, HUENINGKAI)",
        "genre": "演唱會 / VR",
        "description": "全球首創 VR 沉浸式演唱會，零距離感受舞台心跳衝擊。",
        "poster_url": "/static/img/movie_txt.jpg",
        "trailer_url": "https://www.youtube.com/embed/Ay-AWkSorSc",
        "tags": ["VR MM"],
        "ribbon": "VR電影"
    },
    {
        "id": 10,
        "title": "大蟒蛇",
        "title_en": "ANACONDA",
        "release_date": "2025-12-24",
        "status": "now",
        "runtime": 140,
        "director": "Alex Kurtzman",
        "cast": "Dwayne Johnson, Emily Blunt",
        "genre": "冒險 / 驚悚",
        "description": "巨蛇甦醒、捕獵開始，叢林深處的恐懼無處遁形。",
        "poster_url": "/static/img/movie_anaconda.jpg",
        "trailer_url": "https://www.youtube.com/embed/F7YAYshlVDA",
        "tags": ["特別場", "TITAN 特別場"],
        "ribbon": "特別場"
    },
        {
        "id": 14,
        "title": "換乘真愛",
        "title_en": "ETERNITY",
        "release_date": "2025-11-28",
        "status": "now",
        "runtime": 110,
        "director": "Billie Piper",
        "cast": "Matthew Goode, Emily Blunt",
        "genre": "愛情 / 劇情",
        "description": "在命運的交錯月台，一段錯過又重逢的愛情故事。",
        "poster_url": "/static/img/movie_eternity.jpg",
        "trailer_url": "https://www.youtube.com/embed/lROo8j8lXwk",
        "tags": ["數位"],
        "ribbon": "護 6+"
    },
    {
        "id": 15,
        "title": "限時營救",
        "title_en": "LIONESS",
        "release_date": "2025-11-28",
        "status": "now",
        "runtime": 128,
        "director": "Kate Beckinsale",
        "cast": "Kate Beckinsale",
        "genre": "動作 / 追殺",
        "description": "她是獵人也是獵物，在城市間展開一場限時救援任務。",
        "poster_url": "/static/img/movie_lioness.jpg",
        "trailer_url": "https://www.youtube.com/embed/vAULe5VBw4s",
        "tags": ["數位"],
        "ribbon": "輔 15+"
    },
    {
        "id": 16,
        "title": "女孩",
        "title_en": "GIRL",
        "release_date": "2025-10-31",
        "status": "now",
        "runtime": 118,
        "director": "白石和彌",
        "cast": "白鹿, 林品彤",
        "genre": "成長 / 劇情",
        "description": "青春裡的迷惘與微光，女孩們踏上成長旅途。",
        "poster_url": "/static/img/movie_girl.jpg",
        "trailer_url": "https://www.youtube.com/embed/5slHQOBCDf4",
        "tags": ["數位"],
        "ribbon": "輔 12+"
    },
    {
        "id": 17,
        "title": "左撇子女孩",
        "title_en": "LEFT HANDED GIRL",
        "release_date": "2025-10-31",
        "status": "now",
        "runtime": 120,
        "director": "林育賢",
        "cast": "李沐, 宋芸樺",
        "genre": "劇情",
        "description": "愛與選擇，在青春裡留下最深刻的印記。",
        "poster_url": "/static/img/movie_lefthand.jpg",
        "trailer_url": "https://www.youtube.com/embed/sjp_UuBZI_Q",
        "tags": ["數位"],
        "ribbon": "輔 12+"
    },
    {
        "id": 18,
        "title": "ONE IN A MILL10N",
        "title_en": "ONE IN A MILL10N",
        "release_date": "2025-10-20",
        "status": "now",
        "runtime": 98,
        "director": "JYP STUDIO",
        "cast": "TWICE",
        "genre": "音樂 / 演唱會",
        "description": "她們是唯一，不容取代的存在。",
        "poster_url": "/static/img/movie_twice.jpg",
        "trailer_url": "https://www.youtube.com/embed/eXRoI1k5qks",
        "tags": ["數位 應援場"],
        "ribbon": "普 0+"
    },
    {
        "id": 19,
        "title": "一百公尺。",
        "title_en": "100 METERS",
        "release_date": "2025-10-03",
        "status": "now",
        "runtime": 115,
        "director": "魏德聖",
        "cast": "許光漢, 王淨",
        "genre": "運動 / 勵志",
        "description": "每一步都值得，人生的賽跑沒有終點。",
        "poster_url": "/static/img/movie_100m.jpg",
        "trailer_url": "https://www.youtube.com/embed/zPiktFibtKU",
        "tags": ["數位"],
        "ribbon": "普 0+"
    },
    {
        "id": 20,
        "title": "我家的事",
        "title_en": "FAMILY MATTERS",
        "release_date": "2025-09-12",
        "status": "now",
        "runtime": 124,
        "director": "楊雅喆",
        "cast": "許瑋甯, 張睿家",
        "genre": "家庭 / 親情",
        "description": "家，是最複雜也是最溫暖的地方。",
        "poster_url": "/static/img/movie_family.jpg",
        "trailer_url": "https://www.youtube.com/embed/zPiktFibtKU",
        "tags": ["數位"],
        "ribbon": "護 6+"
    },
    {
        "id": 21,
        "title": "96分鐘",
        "title_en": "96 MINUTES",
        "release_date": "2025-09-05",
        "status": "now",
        "runtime": 96,
        "director": "陳柏霖",
        "cast": "陳柏霖, 張鈞甯",
        "genre": "犯罪 / 懸疑",
        "description": "時間，是唯一的敵人。",
        "poster_url": "/static/img/movie_96.jpg",
        "trailer_url": "https://www.youtube.com/embed/55MGF0stYzk",
        "tags": ["數位"],
        "ribbon": "輔 12+"
    },
    {
        "id": 22,
        "title": "蠟筆小新：超華麗！灼熱的春日部舞者們",
        "title_en": "CRAYON SHINCHAN THE MOVIE SUPER HOT THE SPICY KASUKABE DANCERS",
        "release_date": "2025-08-22",
        "status": "now",
        "runtime": 105,
        "director": "本郷奏多",
        "cast": "小新, 風間",
        "genre": "動畫 / 喜劇",
        "description": "超級舞力重磅登場，春日部街舞嗨翻全城！",
        "poster_url": "/static/img/movie_shinchan.jpg",
        "trailer_url": "https://www.youtube.com/embed/2y6ynU-6ubc",
        "tags": ["數位"],
        "ribbon": "普 0+"
    },
    {
        "id": 23,
        "title": "劇場版「鬼滅之刃」無限城篇 第一章 狹窄座再襲",
        "title_en": "DEMON SLAYER KIMETSU NO YAIBA INFINITY CASTLE",
        "release_date": "2025-08-08",
        "status": "now",
        "runtime": 140,
        "director": "外崎春雄",
        "cast": "花江夏樹, 鬼頭明里",
        "genre": "熱血 / 動作",
        "description": "在無限城再戰，宿命之火永不熄滅。",
        "poster_url": "/static/img/movie_demons.jpg",
        "trailer_url": "https://www.youtube.com/embed/xLnogE9T46o",
        "tags": ["數位"],
        "ribbon": "輔 12+"
    },
    {
        "id": 24,
        "title": "名偵探柯南 獨眼的殘像",
        "title_en": "DETECTIVE CONAN THE MOVIE ONE EYED FLASHBACK",
        "release_date": "2025-06-25",
        "status": "now",
        "runtime": 130,
        "director": "立川讓",
        "cast": "高山南, 山崎和佳奈",
        "genre": "推理 / 犯罪",
        "description": "真相，永遠只有一個。",
        "poster_url": "/static/img/movie_conan.jpg",
        "trailer_url": "https://www.youtube.com/embed/ChPerPg8ZEg",
        "tags": ["IMAX"],
        "ribbon": "護 6+"
    },
    {
        "id": 25,
        "title": "F1電影",
        "title_en": "F1 THE MOVIE",
        "release_date": "2025-06-25",
        "status": "now",
        "runtime": 132,
        "director": "Joseph Kosinski",
        "cast": "Brad Pitt",
        "genre": "賽車 / 競技",
        "description": "極速人生，再創紀錄。",
        "poster_url": "/static/img/movie_f1.jpg",
        "trailer_url": "https://www.youtube.com/embed/pOX7LjrMaQY",
        "tags": ["數位"],
        "ribbon": "護 6+"
    },
]
@app.route("/movies/<int:movie_id>")
def movie_detail(movie_id):
    movie = next((m for m in MOVIES if m["id"] == movie_id), None)
    if not movie:
        return "Movie not found", 404
    return render_template("movies/detail.html", movie=movie)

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
        movies=MOVIES,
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


@app.route("/booking/confirm", methods=["GET", "POST"])
def booking_confirm():
    if request.method == "POST":
        # 檢查是否已登入
        if "user_id" not in session:
            flash("請先登入", "error")
            return redirect(url_for("login"))
        
        # 取得表單資料
        movie_title = request.form.get("movie_title", "電影名稱A")
        theater_name = request.form.get("theater_name", "台北信義威力")
        show_date = request.form.get("show_date", "2025-12-25")
        show_time = request.form.get("show_time", "19:30")
        seats = request.form.get("seats", "G10,G11")
        ticket_count = int(request.form.get("ticket_count", "2"))
        total_price = int(request.form.get("total_price", "750"))
        payment_method = request.form.get("payment_method", "credit_card")
        
        user_id = session["user_id"]
        
        # 建立訂單
        order_id = database.create_order(
            user_id, movie_title, theater_name, show_date, 
            show_time, seats, ticket_count, total_price, payment_method
        )
        
        if order_id:
            flash("訂票成功！", "success")
            return redirect(url_for("order_detail", order_id=order_id))
        else:
            flash("訂票失敗，請重試", "error")
    
    return render_template("booking/confirm.html")


# 4.4 訂票記錄
@app.route("/orders")
def order_list():
    # 檢查是否已登入
    if "user_id" not in session:
        flash("請先登入", "error")
        return redirect(url_for("login"))
    
    user_id = session["user_id"]
    orders = database.get_user_orders(user_id)
    
    return render_template("orders/list.html", orders=orders)


@app.route("/orders/<int:order_id>")
def order_detail(order_id):
    # 檢查是否已登入
    if "user_id" not in session:
        flash("請先登入", "error")
        return redirect(url_for("login"))
    
    user_id = session["user_id"]
    order = database.get_order_by_id(order_id, user_id)
    
    if not order:
        flash("訂單不存在或無權限查看", "error")
        return redirect(url_for("order_list"))
    
    return render_template("orders/detail.html", order=order)




# 後台：會員列表
@app.route("/admin/members")
def admin_members():
    members = get_all_members()
    return render_template("admin/members.html", members=members)

# 刪除會員
@app.route("/admin/member/delete/<int:member_id>", methods=["POST"])
def admin_delete_member(member_id):
    delete_member(member_id)
    flash("會員已成功刪除", "success")
    return redirect(url_for("admin_members"))

# 顯示編輯會員表單
@app.route("/admin/member/edit/<int:member_id>")
def admin_edit_member(member_id):
    member = database.get_member_by_id(member_id)
    if not member:
        flash("會員不存在")
        return redirect(url_for("admin_members"))
    return render_template("admin/edit_member.html", member=member)

# 更新會員資料
@app.route("/admin/member/update/<int:member_id>", methods=["POST"])
def admin_update_member(member_id):
    username = request.form["username"]
    email = request.form["email"]
    phone = request.form["phone"]
    birthday = request.form["birthday"]
    password = request.form["password"]

    # 密碼留空不修改
    if password:
        password_hash = generate_password_hash(password)
    else:
        user = database.get_member_by_id(member_id)
        password_hash = user["password"]

    success = database.update_member(member_id, username, email, phone, birthday, password_hash)
    if success:
        flash("會員資料更新成功")
    else:
        flash("Email 或身份證已存在，更新失敗")

    return redirect(url_for("admin_members"))


if __name__ == "__main__":
    database.init_db()  # <-- 啟動時建立資料表
    database.create_sample_orders()  # 創建示例資料
    app.run(debug=True, host='0.0.0.0', port=5001)