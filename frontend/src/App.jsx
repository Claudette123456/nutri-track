import React, { useState, useEffect } from 'react'
import { Camera, Trash2, Utensils, TrendingUp, Calendar, Home } from 'lucide-react'
import { format } from 'date-fns'
import { fr } from 'date-fns/locale'

const API_URL = '/api'

function App() {
  const [activeTab, setActiveTab] = useState('home')
  const [meals, setMeals] = useState([])
  const [stats, setStats] = useState(null)
  const [period, setPeriod] = useState('daily')
  const [loading, setLoading] = useState(false)
  const [analyzing, setAnalyzing] = useState(false)

  useEffect(() => {
    fetchMeals()
    fetchStats()
  }, [period])

  const fetchMeals = async () => {
    try {
      const res = await fetch(`${API_URL}/meals?limit=50`)
      const data = await res.json()
      setMeals(data)
    } catch (err) {
      console.error('Erreur fetch meals:', err)
    }
  }

  const fetchStats = async () => {
    try {
      const res = await fetch(`${API_URL}/stats/${period}`)
      const data = await res.json()
      setStats(data)
    } catch (err) {
      console.error('Erreur fetch stats:', err)
    }
  }

  const handleCapture = async (e) => {
    const file = e.target.files[0]
    if (!file) return

    setAnalyzing(true)
    
    const formData = new FormData()
    formData.append('image', file)
    formData.append('meal_type', 'other')

    try {
      const res = await fetch(`${API_URL}/meals`, {
        method: 'POST',
        body: formData
      })
      
      if (res.ok) {
        await fetchMeals()
        await fetchStats()
      }
    } catch (err) {
      console.error('Erreur upload:', err)
      alert('Erreur lors de l\'analyse de l\'image')
    } finally {
      setAnalyzing(false)
    }
  }

  const deleteMeal = async (id) => {
    if (!confirm('Supprimer ce repas ?')) return
    
    try {
      await fetch(`${API_URL}/meals/${id}`, { method: 'DELETE' })
      await fetchMeals()
      await fetchStats()
    } catch (err) {
      console.error('Erreur delete:', err)
    }
  }

  const renderHome = () => (
    <>
      {/* Stats */}
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Calories</h3>
          <div className="stat-value calories">
            {stats?.total_calories || 0}
          </div>
        </div>
        <div className="stat-card">
          <h3>Protéines</h3>
          <div className="stat-value proteins">
            {stats?.total_proteins || 0}g
          </div>
        </div>
        <div className="stat-card">
          <h3>Glucides</h3>
          <div className="stat-value">
            {stats?.total_carbs || 0}g
          </div>
        </div>
        <div className="stat-card">
          <h3>Lipides</h3>
          <div className="stat-value">
            {stats?.total_fats || 0}g
          </div>
        </div>
      </div>

      {/* Period selector */}
      <div className="tabs">
        {['daily', 'weekly', 'monthly', 'yearly'].map((p) => (
          <button
            key={p}
            className={`tab ${period === p ? 'active' : ''}`}
            onClick={() => setPeriod(p)}
          >
            {p === 'daily' && 'Aujourd\'hui'}
            {p === 'weekly' && 'Cette semaine'}
            {p === 'monthly' && 'Ce mois'}
            {p === 'yearly' && 'Cette année'}
          </button>
        ))}
      </div>

      {/* Camera */}
      <div className="camera-section">
        <label className="camera-button">
          {analyzing ? (
            <>
              <div className="loading">Analyse en cours...</div>
            </>
          ) : (
            <>
              <Camera />
              <span>Prendre une photo du repas</span>
            </>
          )}
          <input
            type="file"
            accept="image/*"
            capture="environment"
            onChange={handleCapture}
            disabled={analyzing}
            style={{ display: 'none' }}
          />
        </label>
      </div>

      {/* Meals List */}
      <div className="meals-section">
        <h2>Repas récents</h2>
        {meals.length === 0 ? (
          <div className="empty-state">
            Aucun repas enregistré. Prends une photo pour commencer !
          </div>
        ) : (
          meals.map((meal) => (
            <div key={meal.id} className="meal-item">
              {meal.image_path && (
                <img
                  src={meal.image_path}
                  alt={meal.description}
                  className="meal-image"
                />
              )}
              <div className="meal-info">
                <h4>{meal.description || 'Repas'}</h4>
                <p>
                  {format(new Date(meal.created_at), 'PPp', { locale: fr })}
                </p>
                <div className="meal-macros">
                  <span>🔥 {meal.calories} kcal</span>
                  <span>🥩 {meal.proteins}g prot</span>
                </div>
              </div>
              <button
                className="delete-btn"
                onClick={() => deleteMeal(meal.id)}
              >
                <Trash2 size={18} />
              </button>
            </div>
          ))
        )}
      </div>
    </>
  )

  const renderStats = () => (
    <div className="meals-section">
      <h2>Statistiques</h2>
      <p style={{ color: '#6b7280', marginTop: 20 }}>
        Graphiques détaillés à venir dans la prochaine version !
      </p>
      <div style={{ marginTop: 30 }}>
        <h3>Total des repas : {meals.length}</h3>
        <h3 style={{ marginTop: 10 }}>
          Moyenne calories/repas : {meals.length > 0 
            ? Math.round(meals.reduce((a, m) => a + m.calories, 0) / meals.length)
            : 0} kcal
        </h3>
      </div>
    </div>
  )

  return (
    <div className="app">
      <header className="header">
        <h1>
          <Utensils size={28} />
          NutriTrack
        </h1>
      </header>

      {activeTab === 'home' && renderHome()}
      {activeTab === 'stats' && renderStats()}

      <nav className="bottom-nav">
        <button
          className={`nav-btn ${activeTab === 'home' ? 'active' : ''}`}
          onClick={() => setActiveTab('home')}
        >
          <Home size={24} />
          <span>Accueil</span>
        </button>
        <button
          className={`nav-btn ${activeTab === 'stats' ? 'active' : ''}`}
          onClick={() => setActiveTab('stats')}
        >
          <TrendingUp size={24} />
          <span>Stats</span>
        </button>
      </nav>
    </div>
  )
}

export default App
