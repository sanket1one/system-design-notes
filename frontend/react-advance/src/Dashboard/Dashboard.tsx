import  { useContext } from 'react'
import { ThemeContext } from '../App';

export default function Dashboard() {
    const { styles, currentTheme, toggleTheme } = useContext(ThemeContext);
    
    return (
        <>
        <h1 style={styles}>Dashboard</h1>
        <p>Current Theme: {currentTheme}</p>
        <button onClick={toggleTheme}>Toggle Theme</button>
        
        </>
    )
}