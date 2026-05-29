import { createContext, useEffect, useState } from 'react'
import Dashboard from './Dashboard/Dashboard'
import './App.css'

export const ThemeContext = createContext(undefined)

const themes = {
  light: { background: '#ffffff', text: '#333333', card: '#f9f9f9', border: '#ddd' },
  dark: { background: '#1e1e1e', text: '#ffffff', card: '#2d2d2d', border: '#444' }
};

function useDebounce(value,  delay){
  const [debouncedValue, setDebouncedValue] = useState(value);
  
  useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedValue(value)
    }, delay)

    return () => clearTimeout(handler)
  }, [value, delay])

  return debouncedValue
}

function App() {
  const [currentTheme, setCurrentTheme] = useState('light')

  const toggleTheme = () => {
    setCurrentTheme(prev => prev === 'light' ? 'dark' : 'light')
  }

  return (
    <ThemeContext.Provider value={{styles: themes[currentTheme], currentTheme, toggleTheme}}>
      <Dashboard />
    </ThemeContext.Provider>
      
  )
}

export default App
