from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

def sentiment_analysis(sentence):
    sid_obj = SentimentIntensityAnalyzer()
    sentiment_dict = sid_obj.polarity_scores(sentence)

    sentiment = None
    sentiment_score = None
    
    if sentiment_dict['compound'] >= 0.05:
        sentiment = "Positive"
        sentiment_score = sentiment_dict['pos']*100

    elif sentiment_dict['compound'] <= -0.05:
        sentiment = "Negative"
        sentiment_score = sentiment_dict['neg']*100
    else:
        sentiment = "Neutral"
        sentiment_score = sentiment_dict['neu']*100

    return sentiment, sentiment_score