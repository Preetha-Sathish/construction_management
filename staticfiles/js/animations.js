// Animations JS 
// Animation JavaScript File

// Intersection Observer for scroll animations
const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.classList.add('animate-in');
            observer.unobserve(entry.target);
        }
    });
}, observerOptions);

// Observe elements with animation classes
document.addEventListener('DOMContentLoaded', function() {
    // Observe fade-in elements
    document.querySelectorAll('.fade-in, .animate-on-scroll').forEach(el => {
        observer.observe(el);
    });
    
    // Parallax effect
    initParallax();
    
    // Counter animations
    initCounters();
    
    // Typing effect
    initTypingEffect();
    
    // Hover animations
    initHoverAnimations();
    
    // Page transitions
    initPageTransitions();
    
    // Loading animations
    initLoadingAnimation();
});

// Parallax effect
function initParallax() {
    window.addEventListener('scroll', () => {
        document.querySelectorAll('.parallax').forEach(el => {
            const speed = el.dataset.speed || 0.5;
            const yPos = -(window.scrollY * speed);
            el.style.transform = `translateY(${yPos}px)`;
        });
    });
}

// Counter animation
function initCounters() {
    const counterObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const counters = entry.target.querySelectorAll('.counter');
                counters.forEach(counter => {
                    const target = parseInt(counter.dataset.target);
                    const duration = parseInt(counter.dataset.duration) || 2000;
                    const step = target / (duration / 16); // 60fps
                    
                    let current = 0;
                    const timer = setInterval(() => {
                        current += step;
                        if (current >= target) {
                            counter.textContent = target;
                            clearInterval(timer);
                        } else {
                            counter.textContent = Math.round(current);
                        }
                    }, 16);
                });
                counterObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.5 });
    
    document.querySelectorAll('.counter-section').forEach(section => {
        counterObserver.observe(section);
    });
}

// Typing effect
function initTypingEffect() {
    const typingElements = document.querySelectorAll('.typing-effect');
    
    typingElements.forEach(el => {
        const text = el.dataset.text || el.textContent;
        const speed = parseInt(el.dataset.speed) || 100;
        let i = 0;
        
        el.textContent = '';
        
        function type() {
            if (i < text.length) {
                el.textContent += text.charAt(i);
                i++;
                setTimeout(type, speed);
            }
        }
        
        // Start typing when element is visible
        const typingObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    type();
                    typingObserver.unobserve(entry);
                }
            });
        }, { threshold: 0.5 });
        
        typingObserver.observe(el);
    });
}

// Hover animations
function initHoverAnimations() {
    // Card hover effects
    document.querySelectorAll('.hover-lift').forEach(el => {
        el.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-10px)';
        });
        
        el.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });
    
    // Scale on hover
    document.querySelectorAll('.hover-scale').forEach(el => {
        el.addEventListener('mouseenter', function() {
            this.style.transform = 'scale(1.05)';
        });
        
        el.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1)';
        });
    });
    
    // Rotate on hover
    document.querySelectorAll('.hover-rotate').forEach(el => {
        el.addEventListener('mouseenter', function() {
            this.style.transform = 'rotate(5deg)';
        });
        
        el.addEventListener('mouseleave', function() {
            this.style.transform = 'rotate(0)';
        });
    });
    
    // Shine effect
    document.querySelectorAll('.hover-shine').forEach(el => {
        el.addEventListener('mouseenter', function(e) {
            const rect = this.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            
            this.style.setProperty('--shine-x', `${x}px`);
            this.style.setProperty('--shine-y', `${y}px`);
            this.classList.add('shining');
        });
        
        el.addEventListener('mouseleave', function() {
            this.classList.remove('shining');
        });
    });
}

// Page transitions
function initPageTransitions() {
    // Fade in page on load
    document.body.classList.add('page-enter');
    
    window.addEventListener('load', () => {
        document.body.classList.remove('page-enter');
        document.body.classList.add('page-enter-active');
    });
    
    // Smooth page transitions for internal links
    document.querySelectorAll('a:not([target="_blank"]):not([href^="#"]):not([href^="mailto:"])').forEach(link => {
        link.addEventListener('click', function(e) {
            if (this.hostname === window.location.hostname) {
                e.preventDefault();
                
                document.body.classList.add('page-leave');
                
                setTimeout(() => {
                    window.location.href = this.href;
                }, 300);
            }
        });
    });
}

// Loading animation
function initLoadingAnimation() {
    const loader = document.querySelector('.page-loader');
    
    if (loader) {
        // Hide loader when page is loaded
        window.addEventListener('load', () => {
            loader.classList.add('loader-hidden');
            
            setTimeout(() => {
                loader.remove();
            }, 500);
        });
    }
}

// Animate progress bars
function animateProgressBars() {
    document.querySelectorAll('.progress-bar-animate').forEach(bar => {
        const targetWidth = bar.dataset.width || bar.style.width;
        bar.style.width = '0%';
        
        setTimeout(() => {
            bar.style.width = targetWidth;
        }, 100);
    });
}

// Stagger children animation
function staggerChildren(parent, className = 'fade-in', delay = 100) {
    const children = parent.children;
    
    Array.from(children).forEach((child, index) => {
        setTimeout(() => {
            child.classList.add(className);
        }, index * delay);
    });
}

// Floating animation
function initFloatingAnimation() {
    document.querySelectorAll('.float-animation').forEach(el => {
        const duration = el.dataset.duration || 3;
        const distance = el.dataset.distance || 10;
        
        el.style.animation = `float ${duration}s ease-in-out infinite`;
        
        // Add keyframes if not exists
        if (!document.querySelector('#float-keyframes')) {
            const style = document.createElement('style');
            style.id = 'float-keyframes';
            style.textContent = `
                @keyframes float {
                    0%, 100% { transform: translateY(0); }
                    50% { transform: translateY(-${distance}px); }
                }
            `;
            document.head.appendChild(style);
        }
    });
}

// Pulse animation
function initPulseAnimation() {
    document.querySelectorAll('.pulse-animation').forEach(el => {
        el.style.animation = 'pulse 2s ease-in-out infinite';
        
        // Add keyframes if not exists
        if (!document.querySelector('#pulse-keyframes')) {
            const style = document.createElement('style');
            style.id = 'pulse-keyframes';
            style.textContent = `
                @keyframes pulse {
                    0%, 100% { transform: scale(1); }
                    50% { transform: scale(1.05); }
                }
            `;
            document.head.appendChild(style);
        }
    });
}

// Initialize all animations
function initAllAnimations() {
    initFloatingAnimation();
    initPulseAnimation();
    
    // Animate on scroll with AOS-like behavior
    const animateItems = document.querySelectorAll('[data-aos]');
    
    const aosObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const animation = entry.target.dataset.aos;
                const delay = entry.target.dataset.aosDelay || 0;
                
                setTimeout(() => {
                    entry.target.classList.add(`aos-${animation}`);
                }, delay);
                
                aosObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.1 });
    
    animateItems.forEach(item => aosObserver.observe(item));
}

// Run on DOM load
document.addEventListener('DOMContentLoaded', initAllAnimations);