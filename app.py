from flask import Flask, render_template, request
import pickle
import numpy as np

# ------------------ Load data ------------------
popular_df = pickle.load(open('popular.pkl', 'rb'))
books = pickle.load(open('books.pkl', 'rb'))
main_table = pickle.load(open('main_table.pkl', 'rb'))
similarity_scores = pickle.load(open('similarity_scores.pkl', 'rb'))

# ------------------ Initialize app ------------------
app = Flask(__name__)

# ------------------ Home page ------------------
@app.route('/')
def index():
    return render_template(
        'index.html',
        book_name=list(popular_df['Book-Title'].values),
        author=list(popular_df['Book-Author'].values),
        image=list(popular_df['Image-URL-M'].values),
        votes=list(popular_df['num_ratings'].values),
        rating=[round(r, 2) for r in popular_df['avg_ratings'].values]  # 2 decimals
    )


# ------------------ Recommend books ------------------
@app.route('/recommend', methods=['GET', 'POST'])
def recommend():
    if request.method == 'POST':
        user_input = request.form.get('user_input')
        indices = np.where(main_table.index == user_input)[0]
        if len(indices) == 0:
            return render_template('recommend.html', data=[], error="Book not found!")

        index = indices[0]
        similar_items = sorted(list(enumerate(similarity_scores[index])), key=lambda x: x[1], reverse=True)[1:5]

        data = []
        for i in similar_items:
            book_title = main_table.index[i[0]]
            temp_df = books[books['Book-Title'] == book_title].drop_duplicates('Book-Title')
            item = [
                temp_df['Book-Title'].values[0],
                temp_df['Book-Author'].values[0],
                temp_df['Image-URL-M'].values[0]
            ]
            data.append(item)

        return render_template('recommend.html', data=data, error=None)

    # GET request: just show the form
    return render_template('recommend.html', data=[], error=None)

# ------------------ Run server ------------------
if __name__ == '__main__':
    app.run(debug=True)

