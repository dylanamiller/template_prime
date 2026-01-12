import React, { useState, useEffect } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { Elements } from '@stripe/react-stripe-js'
import { loadStripe } from '@stripe/stripe-js'
import PaymentForm from '../components/PaymentForm'
import api from '../services/api'

const stripePromise = loadStripe(import.meta.env.VITE_STRIPE_PUBLISHABLE_KEY)

const Checkout = () => {
  const [plans, setPlans] = useState([])
  const [selectedPlan, setSelectedPlan] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()

  useEffect(() => {
    fetchPlans()
  }, [])

  useEffect(() => {
    const planId = searchParams.get('plan')
    if (planId && plans.length > 0) {
      const plan = plans.find(p => p.id.toString() === planId)
      if (plan) {
        setSelectedPlan(plan)
      }
    }
  }, [searchParams, plans])

  const fetchPlans = async () => {
    try {
      const response = await api.get('/payments/plans')
      setPlans(response.data)
    } catch (error) {
      console.error('Failed to fetch plans:', error)
      setError('Failed to load subscription plans')
    } finally {
      setLoading(false)
    }
  }

  const parseFeatures = (featuresString) => {
    try {
      return JSON.parse(featuresString)
    } catch {
      return []
    }
  }

  const formatPrice = (amount) => {
    return parseFloat(amount).toFixed(2)
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Error</h2>
          <p className="text-gray-600 mb-4">{error}</p>
          <button
            onClick={() => navigate('/pricing')}
            className="btn-primary"
          >
            Back to Pricing
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50 py-12">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-extrabold text-gray-900">
            Complete Your Subscription
          </h1>
          <p className="mt-4 text-lg text-gray-600">
            Choose your plan and enter your payment details
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Plan Selection */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-6">
              Select Plan
            </h2>
            
            <div className="space-y-4">
              {plans.map((plan) => (
                <div
                  key={plan.id}
                  className={`border rounded-lg p-4 cursor-pointer transition-colors ${
                    selectedPlan?.id === plan.id
                      ? 'border-blue-500 bg-blue-50'
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                  onClick={() => setSelectedPlan(plan)}
                >
                  <div className="flex items-center justify-between">
                    <div>
                      <h3 className="text-lg font-medium text-gray-900">
                        {plan.name}
                      </h3>
                      <p className="text-sm text-gray-500">{plan.description}</p>
                    </div>
                    <div className="text-right">
                      <div className="text-2xl font-bold text-gray-900">
                        ${formatPrice(plan.amount)}
                      </div>
                      <div className="text-sm text-gray-500">
                        per {plan.interval}
                      </div>
                    </div>
                  </div>
                  
                  {selectedPlan?.id === plan.id && (
                    <div className="mt-4 pt-4 border-t border-blue-200">
                      <h4 className="text-sm font-medium text-gray-900 mb-2">
                        What's included:
                      </h4>
                      <ul className="space-y-1">
                        {plan.max_users && (
                          <li className="text-sm text-gray-600">
                            • {plan.max_users === null ? 'Unlimited' : plan.max_users} team members
                          </li>
                        )}
                        {plan.max_projects && (
                          <li className="text-sm text-gray-600">
                            • {plan.max_projects === null ? 'Unlimited' : plan.max_projects} projects
                          </li>
                        )}
                        {parseFeatures(plan.features).map((feature, index) => (
                          <li key={index} className="text-sm text-gray-600">
                            • {feature}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Payment Form */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-6">
              Payment Details
            </h2>
            
            {selectedPlan ? (
              <Elements stripe={stripePromise}>
                <PaymentForm selectedPlan={selectedPlan} />
              </Elements>
            ) : (
              <div className="text-center py-8">
                <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1" />
                </svg>
                <h3 className="mt-2 text-sm font-medium text-gray-900">
                  Select a plan
                </h3>
                <p className="mt-1 text-sm text-gray-500">
                  Choose a subscription plan to continue with payment
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Security Notice */}
        <div className="mt-8 bg-blue-50 border border-blue-200 rounded-md p-4">
          <div className="flex">
            <svg className="flex-shrink-0 h-5 w-5 text-blue-400" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M5 9V7a5 5 0 0110 0v2a2 2 0 012 2v5a2 2 0 01-2 2H5a2 2 0 01-2-2v-5a2 2 0 012-2zm8-2v2H7V7a3 3 0 016 0z" clipRule="evenodd" />
            </svg>
            <div className="ml-3">
              <h3 className="text-sm font-medium text-blue-800">
                Secure Payment Processing
              </h3>
              <div className="mt-2 text-sm text-blue-700">
                <p>
                  Your payment information is processed securely through Stripe. 
                  We never store your credit card details on our servers.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Checkout