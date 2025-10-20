import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { useState, useEffect } from 'react'
import Header from './components/Header'
import HomePage from './pages/HomePage'
import ProductPage from './pages/ProductPage'
import CartPage from './pages/CartPage'
import CheckoutPage from './pages/CheckoutPage'
import OrderConfirmationPage from './pages/OrderConfirmationPage'

function App() {
  const [cartId, setCartId] = useState<string | null>(null)
  const [cartItemCount, setCartItemCount] = useState(0)

  useEffect(() => {
    const storedCartId = localStorage.getItem('cartId')
    if (storedCartId) {
      setCartId(storedCartId)
      fetchCartItemCount(storedCartId)
    } else {
      createCart()
    }
  }, [])

  const createCart = async () => {
    try {
      const response = await fetch(`${import.meta.env.VITE_API_URL}/api/cart`, {
        method: 'POST',
      })
      const data = await response.json()
      setCartId(data.cart_id)
      localStorage.setItem('cartId', data.cart_id)
    } catch (error) {
      console.error('Error creating cart:', error)
    }
  }

  const fetchCartItemCount = async (id: string) => {
    try {
      const response = await fetch(`${import.meta.env.VITE_API_URL}/api/cart/${id}`)
      const data = await response.json()
      const count = data.items.reduce((sum: number, item: any) => sum + item.quantity, 0)
      setCartItemCount(count)
    } catch (error) {
      console.error('Error fetching cart:', error)
    }
  }

  const updateCartCount = () => {
    if (cartId) {
      fetchCartItemCount(cartId)
    }
  }

  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <Header cartItemCount={cartItemCount} />
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/product/:id" element={<ProductPage cartId={cartId} onCartUpdate={updateCartCount} />} />
          <Route path="/cart" element={<CartPage cartId={cartId} onCartUpdate={updateCartCount} />} />
          <Route path="/checkout" element={<CheckoutPage cartId={cartId} />} />
          <Route path="/order/:orderId" element={<OrderConfirmationPage />} />
        </Routes>
      </div>
    </Router>
  )
}

export default App
