import { Link } from 'react-router-dom'

function NotFound() {
  return (
    <main>
      <h1>Page not found</h1>
      <Link to="/records">Back to records</Link>
    </main>
  )
}

export default NotFound