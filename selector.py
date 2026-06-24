from sklearn.base import BaseEstimator, TransformerMixin

class SelectorCaracteristicas(BaseEstimator, TransformerMixin):
    def __init__(self, indices):
        self.indices = indices
    def fit(self, X, y=None):
        return self
    def transform(self, X):
        return X[:, self.indices]