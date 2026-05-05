import LandingNav from '../components/landing/LandingNav'
import HeroSection from '../components/landing/HeroSection'
import AboutSection from '../components/landing/AboutSection'
import ServicesSection from '../components/landing/ServicesSection'
import HowItWorksSection from '../components/landing/HowItWorksSection'
import RegisterSection from '../components/landing/RegisterSection'
import PricingSection from '../components/landing/PricingSection'
import TestimonialsSection from '../components/landing/TestimonialsSection'
import ContactSection from '../components/landing/ContactSection'
import LandingFooter from '../components/landing/LandingFooter'
import '../styles/landing.css'

export default function Landing() {
  return (
    <div className="landing-root">
      <LandingNav />
      <HeroSection />
      <AboutSection />
      <ServicesSection />
      <HowItWorksSection />
      <RegisterSection />
      <PricingSection />
      <TestimonialsSection />
      <ContactSection />
      <LandingFooter />
    </div>
  )
}
