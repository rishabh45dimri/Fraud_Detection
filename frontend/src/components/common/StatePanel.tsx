import { AlertCircle, Database, LoaderCircle } from 'lucide-react'
export function LoadingState({ label = 'Loading data…' }: { label?: string }) { return <div className="state-panel"><LoaderCircle className="spin" size={22} /><span>{label}</span></div> }
export function ErrorState({ message }: { message: string }) { return <div className="state-panel error-state"><AlertCircle size={20} /><span>{message}</span></div> }
export function EmptyState({ title, description }: { title: string; description: string }) { return <div className="state-panel empty-state"><Database size={24} /><strong>{title}</strong><span>{description}</span></div> }
