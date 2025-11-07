from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login,logout
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import nltk
from django.contrib.staticfiles import finders
from django.contrib.auth.decorators import login_required

# Consolidate NLTK downloads into a single function
def ensure_nltk_downloads():
	# Only request the standard corpus/tagger names used by the code.
	required_packages = [
		'punkt',
		'averaged_perceptron_tagger',
		'wordnet',
		'omw-1.4'     #open multiingual wordnet word meaning
	]
	for package in required_packages:
		try:
			# download quietly if not already present
			nltk.download(package, quiet=True)
		except Exception as e:
			# Do not raise during request handling; log for operator
			print(f"Warning: failed to download NLTK package {package}: {e}")

# Call this once when module loads
ensure_nltk_downloads()

def home_view(request):
	return render(request,'home.html')


def about_view(request):
	return render(request,'about.html')


def contact_view(request):
	return render(request,'contact.html')

@login_required(login_url="login")
def animation_view(request):
	if request.method == 'POST':
		text = request.POST.get('sen', '').lower()
		# Move stop_words to global constant
		STOP_WORDS = set(["mightn't", 're', 'wasn', 'wouldn', 'be', 'has', 'that', 'does', 'shouldn', 'do', "you've",'off', 'for', "didn't", 'm', 'ain', 'haven', "weren't", 'are', "she's", "wasn't", 'its', "haven't", "wouldn't", 'don', 'weren', 's', "you'd", "don't", 'doesn', "hadn't", 'is', 'was', "that'll", "should've", 'a', 'then', 'the', 'mustn', 'i', 'nor', 'as', "it's", "needn't", 'd', 'am', 'have',  'hasn', 'o', "aren't", "you'll", "couldn't", "you're", "mustn't", 'didn', "doesn't", 'll', 'an', 'hadn', 'whom', 'y', "hasn't", 'itself', 'couldn', 'needn', "shan't", 'isn', 'been', 'such', 'shan', "shouldn't", 'aren', 'being', 'were', 'did', 'ma', 't', 'having', 'mightn', 've', "isn't", "won't"])

		words = word_tokenize(text)
		tagged = nltk.pos_tag(words)
		# Simplify tense detection
		tense = {
			"future": sum(1 for word in tagged if word[1] == "MD"),
			"present": sum(1 for word in tagged if word[1] in ["VBP", "VBZ","VBG"]),
			"past": sum(1 for word in tagged if word[1] in ["VBD", "VBN"]),
			"present_continuous": sum(1 for word in tagged if word[1] in ["VBG"])
		}

		# Lemmatization
		lr = WordNetLemmatizer()
		filtered_text = []
		for word, pos_tag in tagged:
			if word not in STOP_WORDS:
				if pos_tag.startswith('VB'):
					filtered_text.append(lr.lemmatize(word, pos='v'))
				elif pos_tag.startswith(('JJ', 'RB')):
					filtered_text.append(lr.lemmatize(word, pos='a'))
				else:
					filtered_text.append(lr.lemmatize(word))

		# Replace 'I' with 'Me'
		words = ['Me' if word == 'I' else word for word in filtered_text]

		# Add tense indicators
		probable_tense = max(tense, key=tense.get)
		if probable_tense == "past" and tense["past"] >= 1:
			words.insert(0, "Before")
		elif probable_tense == "future" and tense["future"] >= 1 and "Will" not in words:
			words.insert(0, "Will")
		elif probable_tense == "present" and tense["present_continuous"] >= 1:
			words.insert(0, "Now")

		# Process animations
		final_words = []
		for word in words:
			path = word + ".mp4"
			if finders.find(path):
				final_words.append(word)
			else:
				final_words.extend(word)  # Split word into characters

		return render(request, 'animation.html', {'words': final_words, 'text': text})
	else:
		return render(request, 'animation.html')




def signup_view(request):
	if request.method == 'POST':
		form = UserCreationForm(request.POST)
		if form.is_valid():
			user = form.save()
			
			# log the user in
			login(request,user)
			return redirect('animation')
	else:
		form = UserCreationForm()
	return render(request,'signup.html',{'form':form})



def login_view(request):
	if request.method == 'POST':
		form = AuthenticationForm(data=request.POST)
		if form.is_valid():
			#log in user
			user = form.get_user()
			login(request,user)
			if 'next' in request.POST:
				return redirect(request.POST.get('next'))
			else:
				return redirect('animation')
	else:
		form = AuthenticationForm()
	return render(request,'login.html',{'form':form})


def logout_view(request):
	logout(request)
	return redirect("home")
