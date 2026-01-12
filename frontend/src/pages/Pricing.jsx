import React, { useState, useEffect } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'

const Pricing = () => {
  const { isAuthenticated, user } = useAuth()
  const [searchParams] = useSearchParams()
  const [plans, setPlans] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [currentSubscription, setCurrentSubscription] = useState(null)
  
  const isManaging = searchParams.get('manage') === 'true'

  useEffect(() => {
    fetchPlans()
    if (isAuthenticated) {
      fetchCurrentSubscription()
    }
  }, [isAuthenticated])

  const fetchCurrentSubscription = async () => {
    try {
      const response = await api.get('/payments/my-subscription')
      setCurrentSubscription(response.data)
    } catch (error) {
      setCurrentSubscription(null)
    }
  }

  const fetchPlans = async () => {
    try {
      const response = await api.get('/payments/plans')
      setPlans(response.data)
    } catch (error) {
      console.error('Failed to fetch plans:', error)
      setError('Failed to load pricing plans')
      // Fallback to static plans if API fails
      setPlans([
        {
          id: 1,
          name: 'Basic',
          description: 'Perfect for small teams getting started',
          amount: '9.99',
          interval: 'month',
          max_users: 5,
          max_projects: 10,
          features: '["Basic support", "5 team members", "10 projects"]'
        },
        {
          id: 2,
          name: 'Pro',
          description: 'For growing businesses with advanced needs',
          amount: '29.99',
          interval: 'month',
          max_users: 25,
          max_projects: 100,
          features: '["Priority support", "25 team members", "100 projects", "Advanced analytics"]'
        },
        {
          id: 3,
          name: 'Enterprise',
          description: 'For large organizations with custom requirements',
          amount: '99.99',
          interval: 'month',
          max_users: null,
          max_projects: null,
          features: '["24/7 support", "Unlimited users", "Unlimited projects", "Custom integrations", "Dedicated account manager"]'
        }
      ])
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

  return (
    <div className="bg-gray-50 py-12">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="text-center">
          {isManaging && currentSubscription && (
            <div className="mb-6 inline-flex items-center px-4 py-2 rounded-full bg-blue-100 text-blue-800">
              <svg className="w-5 h-5 mr-2" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
              </svg>
              You're currently on the {currentSubscription.plan?.name || 'Unknown'} plan
            </div>
          )}
          <h2 className="text-3xl font-extrabold text-gray-900 sm:text-4xl">
            {isManaging ? 'Manage your subscription' : 'Simple, transparent pricing'}
          </h2>
          <p className="mt-4 text-xl text-gray-600">
            Choose the plan that's right for your business
          </p>
        </div>

        {error && (
          <div className="mt-6 bg-yellow-50 border border-yellow-200 rounded-md p-4">
            <div className="text-sm text-yellow-600">{error}</div>
          </div>
        )}

        {/* Pricing Cards */}
        <div className="mt-12 space-y-4 sm:mt-16 sm:space-y-0 sm:grid sm:grid-cols-2 sm:gap-6 lg:max-w-4xl lg:mx-auto xl:max-w-none xl:mx-0 xl:grid-cols-3">
          {plans.map((plan, index) => (
            <div
              key={plan.id}
              className={`border border-gray-200 rounded-lg shadow-sm divide-y divide-gray-200 ${
                index === 1 ? 'border-blue-500 border-2' : ''
              }`}
            >
              <div className="p-6">
                {index === 1 && (
                  <span className="inline-flex px-4 py-1 rounded-full text-sm font-semibold tracking-wide uppercase bg-blue-500 text-white">
                    Most Popular
                  </span>
                )}
                <h3 className="text-lg leading-6 font-medium text-gray-900 mt-2">
                  {plan.name}
                </h3>
                <p className="mt-4 text-sm text-gray-500">
                  {plan.description}
                </p>
                <p className="mt-8">
                  <span className="text-4xl font-extrabold text-gray-900">
                    ${formatPrice(plan.amount)}
                  </span>
                  <span className="text-base font-medium text-gray-500">
                    /{plan.interval}
                  </span>
                </p>
                <Link
                  to={isAuthenticated ? `/checkout?plan=${plan.id}` : `/signup?plan=${plan.id}`}
                  className={`mt-8 block w-full rounded-md border border-transparent px-6 py-3 text-center font-medium ${
                    currentSubscription?.plan?.id === plan.id
                      ? 'bg-gray-300 text-gray-600 cursor-not-allowed'
                      : index === 1
                      ? 'bg-blue-600 text-white hover:bg-blue-700'
                      : 'bg-blue-50 text-blue-700 hover:bg-blue-100'
                  }`}
                  onClick={(e) => currentSubscription?.plan?.id === plan.id && e.preventDefault()}
                >
                  {currentSubscription?.plan?.id === plan.id 
                    ? 'Current Plan' 
                    : isAuthenticated 
                    ? (currentSubscription ? 'Switch Plan' : 'Subscribe') 
                    : 'Get Started'}
                </Link>
              </div>
              <div className="pt-6 pb-8 px-6">
                <h4 className="text-sm font-medium text-gray-900 tracking-wide uppercase">
                  What's included
                </h4>
                <ul className="mt-6 space-y-4">
                  {plan.max_users && (
                    <li className="flex space-x-3">
                      <svg className="flex-shrink-0 h-5 w-5 text-green-500" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                      </svg>
                      <span className="text-sm text-gray-500">
                        {plan.max_users === null ? 'Unlimited' : plan.max_users} team members
                      </span>
                    </li>
                  )}
                  {plan.max_projects && (
                    <li className="flex space-x-3">
                      <svg className="flex-shrink-0 h-5 w-5 text-green-500" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                      </svg>
                      <span className="text-sm text-gray-500">
                        {plan.max_projects === null ? 'Unlimited' : plan.max_projects} projects
                      </span>
                    </li>
                  )}
                  {parseFeatures(plan.features).map((feature, featureIndex) => (
                    <li key={featureIndex} className="flex space-x-3">
                      <svg className="flex-shrink-0 h-5 w-5 text-green-500" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                      </svg>
                      <span className="text-sm text-gray-500">{feature}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          ))}
        </div>

        {/* FAQ Section */}
        <div className="mt-16">
          <h3 className="text-2xl font-extrabold text-gray-900 text-center">
            Frequently Asked Questions
          </h3>
          <div className="mt-8 grid grid-cols-1 gap-8 lg:grid-cols-2">
            <div>
              <h4 className="text-lg font-medium text-gray-900">
                Can I change my plan later?
              </h4>
              <p className="mt-2 text-gray-600">
                Yes, you can upgrade or downgrade your plan at any time. Changes will be reflected in your next billing cycle.
              </p>
            </div>
            <div>
              <h4 className="text-lg font-medium text-gray-900">
                Is there a free trial?
              </h4>
              <p className="mt-2 text-gray-600">
                All plans come with a 14-day free trial. No credit card required to get started.
              </p>
            </div>
            <div>
              <h4 className="text-lg font-medium text-gray-900">
                What payment methods do you accept?
              </h4>
              <p className="mt-2 text-gray-600">
                We accept all major credit cards and debit cards through our secure Stripe integration.
              </p>
            </div>
            <div>
              <h4 className="text-lg font-medium text-gray-900">
                Can I cancel anytime?
              </h4>
              <p className="mt-2 text-gray-600">
                Yes, you can cancel your subscription at any time. You'll continue to have access until the end of your current billing period.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Pricing