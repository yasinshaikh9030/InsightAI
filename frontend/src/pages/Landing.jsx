import { ArrowRight, BarChart3, BrainCircuit, FileSearch, ShieldCheck, Sparkles } from 'lucide-react';
import { Link } from 'react-router-dom';
import GradientWaves from '../components/landing/GradientWaves';
import ParticleText from '../components/landing/ParticleText';
import './Landing.css';

const capabilities = [
  { icon: BarChart3, title: 'Ask your data anything', text: 'Explore uploaded CSV data through clear, conversational analysis.' },
  { icon: FileSearch, title: 'Understand every document', text: 'Find grounded answers across your PDFs, in seconds.' },
  { icon: BrainCircuit, title: 'Investigate the why', text: 'Trace business changes with evidence-first root cause analysis.' }
];

export default function Landing() {
  return <main className="landing-page">
    <section className="landing-hero">
      <GradientWaves />
      <nav className="landing-nav"><div className="landing-brand"><span className="brand-mark"><Sparkles size={18} /></span>Insight<span>AI</span></div><Link to="/workspace" className="nav-start">Open workspace <ArrowRight size={15} /></Link></nav>
      <div className="hero-content">
        <p className="eyebrow"><span /> Intelligence for every decision</p>
        <ParticleText text="InsightAI" />
        <p className="hero-copy">A quieter, clearer way to understand your business. Turn data and documents into answers you can act on.</p>
        <div className="hero-actions"><Link to="/workspace" className="get-started">Get started <ArrowRight size={18} /></Link><a href="#capabilities" className="learn-more">Explore the platform</a></div>
        <div className="trust-line"><ShieldCheck size={16} /> Your data stays in your workspace</div>
      </div>
      <div className="hero-orb orb-one" /><div className="hero-orb orb-two" />
    </section>
    <section id="capabilities" className="capabilities"><div className="section-heading"><p className="eyebrow">One connected workspace</p><h2>From question to clarity.</h2><p>Everything you need to turn the information you already have into your next best move.</p></div><div className="capability-grid">{capabilities.map(({ icon: Icon, title, text }) => <article key={title} className="capability-card"><div className="capability-icon"><Icon size={21} /></div><h3>{title}</h3><p>{text}</p><Link to="/workspace">Try it now <ArrowRight size={15} /></Link></article>)}</div></section>
  </main>;
}
