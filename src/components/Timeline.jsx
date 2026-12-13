import React from 'react';
import './Timeline.css';

const TimelineItem = ({ companyIcon, companyName, role, skills, date, position, index }) => {
  // Staggered entrance animation per item
  const staggerDelay = index * 0.12;

  return (
    <div
      className={`timeline-item ${position}`}
      style={{ animationDelay: `${staggerDelay}s` }}
    >
      {/* Connector bridging the card to the central line */}
      <div className="timeline-connector" />

      {/* Node marker that sits on the central timeline line */}
      <div className="timeline-node" />

      <div className="timeline-content">
        <div className="timeline-icon">
          <img
            src={`${process.env.PUBLIC_URL}/${companyIcon}`}
            alt={`${companyName} icon`}
            loading="lazy"
            onError={(e) => {
              e.target.style.display = 'none';
            }}
          />
        </div>
        <div className="timeline-text">
          <h3>{companyName}</h3>
          <span className="timeline-role">{role}</span>
          <div className="timeline-skills">
            <span className="timeline-skills-label">Skills</span>
            {skills.map((skill, skillIndex) => (
              <img
                key={skillIndex}
                src={`${process.env.PUBLIC_URL}/images/skills/${skill}`}
                alt={skill.replace(/\.[^/.]+$/, '')}
                title={skill.replace(/\.[^/.]+$/, '')}
                loading="lazy"
              />
            ))}
          </div>
          <span className="timeline-date">{date}</span>
        </div>
      </div>
    </div>
  );
};

const Timeline = () => {
  const timelineData = [
    {
      companyIcon: 'images/company/uniqx.jpg',
      companyName: 'UniQx AI',
      role: 'Fullstack Web Developer',
      skills: ['mongodb.png', 'Express.png', 'reactjs.png', 'nodejs.png', 'Vue.js.png'],
      date: 'June 2020 - April 2021',
      position: 'left',
    },
    {
      companyIcon: 'images/company/acn.png',
      companyName: 'Accenture Inc.',
      role: 'Associate Software Engineer',
      skills: ['spring.png', 'Azure.png', 'reactjs.png'],
      date: 'April 2021 - August 2022',
      position: 'right',
    },
    {
      companyIcon: 'images/company/fujitsu.png',
      companyName: 'Fujitsu',
      role: 'Application Systems Engineer / Consultant',
      skills: ['nodejs.png', 'reactjs.png', 'PostgresSQL.png'],
      date: 'August 2022 - August 2025',
      position: 'left',
    },
    {
      companyIcon: 'images/company/samsung.jpg',
      companyName: 'Samsung',
      role: 'Frontend Engineer',
      skills: ['reactjs.png', 'Next.js.png', 'nodejs.png', 'Express.png', 'spring.png', 'PostgresSQL.png', 'TypeScript.png'],
      date: 'October 2025 - Present',
      position: 'right',
    },
  ];

  return (
    <section className="timeline-section">
      <div className="timeline-header">
        <h2 className="timeline-title">Experience</h2>
        <span className="timeline-subtitle">Professional journey &amp; milestones</span>
      </div>
      <div className="wrapper timeline">
        <div className="timeline-line"></div>
        {timelineData.map((item, index) => (
          <TimelineItem key={index} index={index} {...item} />
        ))}
      </div>
    </section>
  );
};

export default Timeline;
