import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MultiLabelBinarizer
from django.core.cache import cache
import re
from .models import Activity


class ContentBasedRecommendationService:
    """
    Content-based recommendation system for activities.
    
    Uses TF-IDF vectorization on combined text features (highlights, activity_type, price)
    and calculates cosine similarity between activities to provide recommendations.
    """
    
    def __init__(self):
        self.tfidf_vectorizer = None
        self.activity_vectors = None
        self.similarity_matrix = None
        self.activity_ids = None
        self.mlb_activity_type = None
        
    def preprocess_text(self, text):
        """Clean and preprocess text data"""
        if not text or pd.isna(text):
            return ""
        
        # Convert to lowercase and remove special characters
        text = str(text).lower()
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def extract_activity_types(self, activity_type_str):
        """Extract individual activity types from combined strings"""
        if not activity_type_str or pd.isna(activity_type_str):
            return []
        
        # Split by common separators and clean
        types = re.split(r'[•&,;]+', str(activity_type_str))
        return [t.strip().lower() for t in types if t.strip()]
    
    def prepare_features(self, activities):
        """
        Prepare feature vectors for activities.
        
        Combines:
        1. Activity types (one-hot encoded)
        2. Text features from highlights and price (TF-IDF)
        """
        df = pd.DataFrame(list(activities.values(
            'id', 'activity_type', 'highlights', 'price', 'location'
        )))
        
        if df.empty:
            return None, None, None
        
        # Process activity types
        df['activity_types_list'] = df['activity_type'].apply(self.extract_activity_types)
        
        # One-hot encode activity types
        self.mlb_activity_type = MultiLabelBinarizer()
        activity_type_features = self.mlb_activity_type.fit_transform(df['activity_types_list'])
        
        # Combine text features
        df['combined_text'] = (
            df['highlights'].fillna('').apply(self.preprocess_text) + ' ' +
            df['price'].fillna('').apply(self.preprocess_text) + ' ' +
            df['location'].fillna('').apply(self.preprocess_text)
        )
        
        # TF-IDF vectorization for text features
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=1,
            max_df=0.8
        )
        
        text_features = self.tfidf_vectorizer.fit_transform(df['combined_text'])
        
        # Combine activity type and text features
        combined_features = np.hstack([
            activity_type_features * 2.0,  # Give more weight to activity types
            text_features.toarray()
        ])
        
        return combined_features, df['id'].values, df
    
    def build_similarity_matrix(self):
        """Build the similarity matrix for all activities"""
        cache_key = 'activity_similarity_matrix'
        cached_data = cache.get(cache_key)
        
        if cached_data:
            self.similarity_matrix = cached_data['similarity_matrix']
            self.activity_ids = cached_data['activity_ids']
            self.tfidf_vectorizer = cached_data['tfidf_vectorizer']
            self.mlb_activity_type = cached_data['mlb_activity_type']
            return
        
        activities = Activity.objects.all()
        
        if not activities.exists():
            return
        
        # Prepare features
        self.activity_vectors, self.activity_ids, df = self.prepare_features(activities)
        
        if self.activity_vectors is None:
            return
        
        # Calculate cosine similarity matrix
        self.similarity_matrix = cosine_similarity(self.activity_vectors)
        
        # Cache the results for 1 hour
        cache.set(cache_key, {
            'similarity_matrix': self.similarity_matrix,
            'activity_ids': self.activity_ids,
            'tfidf_vectorizer': self.tfidf_vectorizer,
            'mlb_activity_type': self.mlb_activity_type,
        }, 3600)
    
    def get_recommendations(self, activity_id, num_recommendations=5):
        """
        Get recommendations for a specific activity.
        
        Args:
            activity_id: ID of the activity to get recommendations for
            num_recommendations: Number of recommendations to return
            
        Returns:
            List of Activity objects representing recommendations
        """
        if self.similarity_matrix is None:
            self.build_similarity_matrix()
        
        if self.similarity_matrix is None or activity_id not in self.activity_ids:
            return Activity.objects.none()
        
        # Get the index of the activity
        activity_index = np.where(self.activity_ids == activity_id)[0]
        
        if len(activity_index) == 0:
            return Activity.objects.none()
        
        activity_index = activity_index[0]
        
        # Get similarity scores for this activity
        similarity_scores = self.similarity_matrix[activity_index]
        
        # Get indices of most similar activities (excluding the activity itself)
        similar_indices = similarity_scores.argsort()[::-1][1:num_recommendations+1]
        
        # Get the activity IDs
        recommended_activity_ids = self.activity_ids[similar_indices]
        
        # Return Activity objects in the same order
        activities = Activity.objects.filter(id__in=recommended_activity_ids)
        
        # Maintain the order from similarity scores
        activity_dict = {activity.id: activity for activity in activities}
        ordered_activities = [activity_dict[id] for id in recommended_activity_ids if id in activity_dict]
        
        return ordered_activities
    
    def get_recommendations_by_preferences(self, preferred_types=None, preferred_keywords=None, 
                                         excluded_ids=None, num_recommendations=10):
        """
        Get recommendations based on user preferences.
        
        Args:
            preferred_types: List of preferred activity types
            preferred_keywords: List of keywords the user is interested in
            excluded_ids: List of activity IDs to exclude
            num_recommendations: Number of recommendations to return
            
        Returns:
            List of Activity objects representing recommendations
        """
        if self.similarity_matrix is None:
            self.build_similarity_matrix()
        
        if self.similarity_matrix is None:
            return Activity.objects.none()
        
        # Create a user preference vector
        user_vector = self._create_user_preference_vector(preferred_types, preferred_keywords)
        
        if user_vector is None:
            return Activity.objects.none()
        
        # Calculate similarity between user preferences and all activities
        user_similarity = cosine_similarity([user_vector], self.activity_vectors)[0]
        
        # Get indices sorted by similarity
        similar_indices = user_similarity.argsort()[::-1]
        
        # Filter out excluded activities
        if excluded_ids:
            excluded_indices = []
            for i, activity_id in enumerate(self.activity_ids):
                if activity_id in excluded_ids:
                    excluded_indices.append(i)
            similar_indices = [i for i in similar_indices if i not in excluded_indices]
        
        # Get top recommendations
        top_indices = similar_indices[:num_recommendations]
        recommended_activity_ids = self.activity_ids[top_indices]
        
        # Return Activity objects
        activities = Activity.objects.filter(id__in=recommended_activity_ids)
        activity_dict = {activity.id: activity for activity in activities}
        ordered_activities = [activity_dict[id] for id in recommended_activity_ids if id in activity_dict]
        
        return ordered_activities
    
    def _create_user_preference_vector(self, preferred_types=None, preferred_keywords=None):
        """Create a user preference vector based on preferences"""
        if not self.tfidf_vectorizer or not self.mlb_activity_type:
            return None
        
        # Create activity type vector
        activity_type_vector = np.zeros(len(self.mlb_activity_type.classes_))
        if preferred_types:
            processed_types = [self.preprocess_text(t) for t in preferred_types]
            for ptype in processed_types:
                if ptype in self.mlb_activity_type.classes_:
                    idx = list(self.mlb_activity_type.classes_).index(ptype)
                    activity_type_vector[idx] = 1.0
        
        # Create text vector
        text_vector = np.zeros(len(self.tfidf_vectorizer.get_feature_names_out()))
        if preferred_keywords:
            keywords_text = ' '.join([self.preprocess_text(k) for k in preferred_keywords])
            if keywords_text.strip():
                try:
                    keyword_vector = self.tfidf_vectorizer.transform([keywords_text])
                    text_vector = keyword_vector.toarray()[0]
                except:
                    pass
        
        # Combine vectors (same as in prepare_features)
        combined_vector = np.hstack([
            activity_type_vector * 2.0,  # Give more weight to activity types
            text_vector
        ])
        
        return combined_vector
    
    def invalidate_cache(self):
        """Invalidate the cached similarity matrix"""
        cache.delete('activity_similarity_matrix')


# Singleton instance
recommendation_service = ContentBasedRecommendationService()