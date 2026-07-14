from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import nltk
import os

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')
try:
    nltk.data.find('taggers/averaged_perceptron_tagger')
except LookupError:
    nltk.download('averaged_perceptron_tagger')
try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')
try:
    nltk.data.find('corpora/omw-1.4')
except LookupError:
    nltk.download('omw-1.4')

# Pre-load WordNet to avoid LazyCorpusLoader issues
try:
    from nltk.corpus import wordnet as wn
    # Access WordNet to ensure it's properly loaded
    _ = wn.synsets('test')
except Exception:
    # If pre-loading fails, it will be handled when lemmatizer is used
    pass

app = Flask(__name__, static_folder='assets', template_folder='templates')

# Build a case-insensitive map of available mp4 assets: lowercased stem -> actual filename
def _build_asset_map():
    mapping = {}
    try:
        for fn in os.listdir(app.static_folder):
            if fn.lower().endswith('.mp4'):
                stem = os.path.splitext(fn)[0]
                mapping[stem.lower()] = fn
    except Exception:
        pass
    return mapping

ASSET_MAP = _build_asset_map()
app.config['SECRET_KEY'] = 'your-secret-key-here'  


login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


class User(UserMixin):
    def __init__(self, id):
        self.id = id
        

users = {}

@login_manager.user_loader
def load_user(user_id):
    return User(user_id) if user_id in users else None

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/animation', methods=['GET', 'POST'])
@login_required
def animation():
    if request.method == 'POST':
        text = request.form.get('sen', '').lower()
        
       
        words = word_tokenize(text)
        tagged = nltk.pos_tag(words)
        
       
        tense = {
            "future": len([word for word in tagged if word[1] == "MD"]),
            "present": len([word for word in tagged if word[1] in ["VBP", "VBZ","VBG"]]),
            "past": len([word for word in tagged if word[1] in ["VBD", "VBN"]]),
            "present_continuous": len([word for word in tagged if word[1] in ["VBG"]])
        }

        
        stop_words = set(["mightn't", 're', 'wasn', 'wouldn', 'be', 'has', 'that', 'does', 'shouldn', 'do', "you've",
                         'off', 'for', "didn't", 'm', 'ain', 'haven', "weren't", 'are', "she's", "wasn't", 'its', 
                         "haven't", "wouldn't", 'don', 'weren', 's', "you'd", "don't", 'doesn', "hadn't", 'is', 'was', 
                         "that'll", "should've", 'a', 'then', 'the', 'mustn', 'i', 'nor', 'as', "it's", "needn't", 
                         'd', 'am', 'have',  'hasn', 'o', "aren't", "you'll", "couldn't", "you're", "mustn't", 'didn', 
                         "doesn't", 'll', 'an', 'hadn', 'whom', 'y', "hasn't", 'itself', 'couldn', 'needn', "shan't", 
                         'isn', 'been', 'such', 'shan', "shouldn't", 'aren', 'being', 'were', 'did', 'ma', 't', 
                         'having', 'mightn', 've', "isn't", "won't"])

    
        lr = WordNetLemmatizer()
        filtered_text = []
        for w, p in zip(words, tagged):
            if w not in stop_words:
                if p[1] in ['VBG', 'VBD', 'VBZ', 'VBN', 'NN']:
                    filtered_text.append(lr.lemmatize(w, pos='v'))
                elif p[1] in ['JJ', 'JJR', 'JJS', 'RBR', 'RBS']:
                    filtered_text.append(lr.lemmatize(w, pos='a'))
                else:
                    filtered_text.append(lr.lemmatize(w))

        
        words = filtered_text
        words = ['Me' if w == 'I' else w for w in words]
        
        
        probable_tense = max(tense, key=tense.get)
        if probable_tense == "past" and tense["past"] >= 1:
            words = ["Before"] + words
        elif probable_tense == "future" and tense["future"] >= 1:
            if "Will" not in words:
                words = ["Will"] + words
        elif probable_tense == "present" and tense["present_continuous"] >= 1:
            words = ["Now"] + words

        filtered_text = []
        for w in words:
            # try to resolve using case-insensitive asset map first
            mapped = ASSET_MAP.get(w.lower())
            if mapped:
                # append the actual stem (without extension) so templates use the real filename
                filtered_text.append(os.path.splitext(mapped)[0])
            else:
                path = os.path.join(app.static_folder, f"{w}.mp4")
                if not os.path.exists(path):
                    filtered_text.extend(list(w))
                else:
                    filtered_text.append(w)
        
        return render_template('animation.html', words=filtered_text, text=text)
    
    return render_template('animation.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        password_confirm = request.form.get('password_confirm')
        
        if not username or not password:
            flash('Username and password are required')
            return redirect(url_for('signup'))
        
        if password != password_confirm:
            flash('Passwords do not match')
            return redirect(url_for('signup'))
        
        if username in users:
            flash('Username already exists')
            return redirect(url_for('signup'))
        
        users[username] = generate_password_hash(password)
        user = User(username)
        login_user(user)
        return redirect(url_for('animation'))
    
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username in users and check_password_hash(users[username], password):
            user = User(username)
            login_user(user)
            next_page = request.form.get('next') or request.args.get('next')
            return redirect(next_page or url_for('animation'))
        
        flash('Invalid username or password')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))


@app.route('/_debug_assets')
def _debug_assets():
    # helpful debugging endpoint to inspect static folder and asset map
    static_path = os.path.abspath(app.static_folder)
    files = []
    try:
        files = os.listdir(static_path)
    except Exception:
        files = []
    return {
        'static_folder': static_path,
        'exists_Hello.mp4': ('Hello.mp4' in files),
        'asset_map_keys_count': len(ASSET_MAP),
        'asset_map_sample': list(ASSET_MAP.items())[:10]
    }


@app.route('/static/<path:filename>')
def static_files(filename):
    # explicit static file serving from assets directory
    return send_from_directory(app.static_folder, filename)

if __name__ == '__main__':
    # disable the reloader when launching from background processes to avoid parent process exit
    app.run(debug=True, port=8083, use_reloader=False)