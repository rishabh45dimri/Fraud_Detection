import { Link } from 'react-router-dom'
export default function NotFound() { return <div className="panel not-found"><div className="eyebrow">404 / NOT FOUND</div><h2>This page doesn't exist</h2><p>The requested page is not part of this workspace.</p><Link className="primary-button" to="/">Return to dashboard</Link></div> }
