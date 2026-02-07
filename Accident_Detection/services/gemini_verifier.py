"""
Gemini AI Verification Service
"""
import time
import google.generativeai as genai


def verify_with_gemini(clip_path, api_key, model_name="gemini-2.5-flash", detection_type="accident"):
    """
    Send clip to Gemini for verification and severity/threat assessment
    
    Args:
        clip_path: Path to video clip
        api_key: Gemini API key
        model_name: Gemini model name
        detection_type: 'accident', 'weapon', 'explosion', or 'violence' to determine analysis type
    
    Returns:
        dict with structured analysis
    """
    genai.configure(api_key=api_key)
    
    print(f"  Uploading to Gemini: {clip_path}...")
    video_file = genai.upload_file(path=clip_path)
    
    # Wait for processing
    while video_file.state.name == "PROCESSING":
        time.sleep(2)
        video_file = genai.get_file(video_file.name)
    
    if video_file.state.name == "FAILED":
        raise ValueError(f"Video processing failed")
    
    print(f"  Analyzing...")
    
    # Initialize model
    model = genai.GenerativeModel(model_name=model_name)
    
    # Different prompts based on detection type
    if detection_type == "weapon":
        prompt = """Analyze this video clip carefully and provide:

1. WEAPON VERIFICATION: Is there a visible weapon (gun, knife, or other dangerous weapon) in this video? (YES/NO)

2. DESCRIPTION: Describe what is happening in the video, focusing on:
   - Type of weapon visible (if any)
   - Context of the scene (robbery, threat, normal handling)
   - Person(s) with weapon and their actions
   - Environmental context

3. THREAT LEVEL: Rate the threat level from 0-10:
   - 0: No weapon detected or false positive
   - 1-3: Low threat (weapon present but secured, holstered, or non-threatening context)
   - 4-6: Moderate threat (weapon visible and accessible, uncertain intent)
   - 7-9: High threat (weapon brandished, threatening behavior)
   - 10: Critical threat (weapon actively used, imminent danger)

Format your response as:
WEAPON_DETECTED: [YES/NO]
THREAT_LEVEL: [0-10]
DESCRIPTION: [2-3 sentences describing the scene]"""
    
    elif detection_type == "explosion":
        prompt = """Analyze this video clip carefully and provide:

1. EXPLOSION VERIFICATION: Is there a visible explosion, blast, or detonation in this video? (YES/NO)

2. DESCRIPTION: Describe what is happening in the video, focusing on:
   - Type and scale of explosion (fireball, blast wave, smoke)
   - Source or cause (if visible)
   - Surrounding environment and structures affected
   - Secondary effects (fire, debris, damage)

3. SEVERITY SCORE: Rate the explosion severity from 0-10:
   - 0: No explosion detected or false positive
   - 1-3: Minor blast (small fire, controlled burn, fireworks)
   - 4-6: Moderate explosion (localized damage, visible blast)
   - 7-9: Severe explosion (significant destruction, large fireball)
   - 10: Catastrophic explosion (massive blast, widespread devastation)

Format your response as:
EXPLOSION_DETECTED: [YES/NO]
SEVERITY: [0-10]
DESCRIPTION: [2-3 sentences describing the incident]"""
    
    elif detection_type == "violence":
        prompt = """Analyze this video clip carefully and provide:

1. VIOLENCE VERIFICATION: Is there visible physical violence, fighting, or assault in this video? (YES/NO)

2. DESCRIPTION: Describe what is happening in the video, focusing on:
   - Type of violence (fighting, assault, altercation)
   - Number of people involved
   - Actions and aggression level
   - Context of the confrontation

3. SEVERITY SCORE: Rate the violence severity from 0-10:
   - 0: No violence detected or false positive
   - 1-3: Minor altercation (verbal conflict, pushing, minor scuffle)
   - 4-6: Moderate violence (active fighting, punching, visible aggression)
   - 7-9: Severe violence (brutal assault, weapons involved, multiple attackers)
   - 10: Critical violence (life-threatening assault, extreme brutality)

Format your response as:
VIOLENCE_DETECTED: [YES/NO]
SEVERITY: [0-10]
DESCRIPTION: [2-3 sentences describing the incident]"""
    
    else:  # accident
        prompt = """Analyze this video clip carefully and provide:

1. ACCIDENT VERIFICATION: Is there a vehicle accident/crash in this video? (YES/NO)

2. DESCRIPTION: Describe what is happening in the video, focusing on:
   - Type of vehicles involved
   - Nature of the collision/incident
   - Visible damage or impact
   - Environmental conditions (if relevant)

3. SEVERITY SCORE: Rate the accident severity from 0-10:
   - 0: No accident detected
   - 1-3: Minor incident (fender bender, slight contact)
   - 4-6: Moderate accident (visible damage, potential injuries)
   - 7-9: Severe accident (significant damage, likely injuries)
   - 10: Critical accident (catastrophic damage, high injury risk)

Format your response as:
ACCIDENT: [YES/NO]
SEVERITY: [0-10]
DESCRIPTION: [2-3 sentences describing the incident]"""

    # Generate response
    response = model.generate_content([video_file, prompt])
    
    # Parse response
    response_text = response.text
    print(f"  [DEBUG] Raw Gemini response:\n{response_text}\n")
    
    if detection_type == "weapon":
        # Parse weapon detection response
        is_weapon_incident = False
        weapon_text = "NO"
        threat_level = 0
        description = ""
        
        lines = response_text.split('\n')
        for i, line in enumerate(lines):
            line_upper = line.upper()
            
            if 'WEAPON_DETECTED:' in line_upper or 'WEAPON:' in line_upper:
                if 'YES' in line_upper:
                    is_weapon_incident = True
                    weapon_text = "YES"
                else:
                    is_weapon_incident = False
                    weapon_text = "NO"
            
            elif 'THREAT_LEVEL:' in line_upper or 'THREAT' in line_upper:
                try:
                    threat_level = int(''.join(filter(str.isdigit, line.split(':')[-1])))
                    threat_level = max(0, min(10, threat_level))
                except:
                    threat_level = 5 if is_weapon_incident else 0
            
            elif 'DESCRIPTION:' in line_upper:
                desc_start = line.find(':') + 1
                description = line[desc_start:].strip()
                
                for j in range(i + 1, len(lines)):
                    next_line = lines[j].strip()
                    if next_line and not any(marker in next_line.upper() for marker in ['WEAPON_DETECTED:', 'WEAPON:', 'THREAT_LEVEL:', 'THREAT:', 'DESCRIPTION:']):
                        description += " " + next_line
                    elif next_line and any(marker in next_line.upper() for marker in ['WEAPON_DETECTED:', 'WEAPON:', 'THREAT_LEVEL:', 'THREAT:', 'DESCRIPTION:']):
                        break
        
        try:
            genai.delete_file(video_file.name)
        except:
            pass
        
        # Fallback description if empty
        if not description.strip():
            if is_weapon_incident:
                weapon_classes = ", ".join(set([c for c in ['gun', 'knife', 'weapon'] if any(w in response_text.lower() for w in [c])]))
                description = f"Weapon detected in the footage. Threat level assessed at {threat_level}/10."
                if weapon_classes:
                    description = f"{weapon_classes.capitalize()} detected in the footage. Threat level assessed at {threat_level}/10."
            else:
                description = "No weapon detected or false positive."
        
        return {
            'is_weapon_incident': is_weapon_incident,
            'WEAPON_DETECTED': weapon_text,
            'THREAT_LEVEL': threat_level,
            'DESCRIPTION': description.strip(),
        }
    
    elif detection_type == "explosion":
        # Parse explosion detection response
        is_explosion = False
        explosion_text = "NO"
        severity_score = 0
        description = ""
        
        lines = response_text.split('\n')
        for i, line in enumerate(lines):
            line_upper = line.upper()
            
            if 'EXPLOSION_DETECTED:' in line_upper or 'EXPLOSION:' in line_upper:
                if 'YES' in line_upper:
                    is_explosion = True
                    explosion_text = "YES"
                else:
                    is_explosion = False
                    explosion_text = "NO"
            
            elif 'SEVERITY:' in line_upper or 'SEVERITY' in line_upper:
                try:
                    severity_score = int(''.join(filter(str.isdigit, line.split(':')[-1])))
                    severity_score = max(0, min(10, severity_score))
                except:
                    severity_score = 5 if is_explosion else 0
            
            elif 'DESCRIPTION:' in line_upper:
                desc_start = line.find(':') + 1
                description = line[desc_start:].strip()
                
                for j in range(i + 1, len(lines)):
                    next_line = lines[j].strip()
                    if next_line and not any(marker in next_line.upper() for marker in ['EXPLOSION_DETECTED:', 'EXPLOSION:', 'SEVERITY:', 'DESCRIPTION:']):
                        description += " " + next_line
                    elif next_line and any(marker in next_line.upper() for marker in ['EXPLOSION_DETECTED:', 'EXPLOSION:', 'SEVERITY:', 'DESCRIPTION:']):
                        break
        
        try:
            genai.delete_file(video_file.name)
        except:
            pass
        
        # Fallback description if empty
        if not description.strip():
            if is_explosion:
                description = f"Explosion detected with severity level {severity_score}/10."
            else:
                description = "No explosion detected or false positive."
        
        return {
            'is_explosion': is_explosion,
            'EXPLOSION_DETECTED': explosion_text,
            'SEVERITY': severity_score,
            'DESCRIPTION': description.strip(),
        }
    
    elif detection_type == "violence":
        # Parse violence detection response
        is_violence = False
        violence_text = "NO"
        severity_score = 0
        description = ""
        
        lines = response_text.split('\n')
        for i, line in enumerate(lines):
            line_upper = line.upper()
            
            if 'VIOLENCE_DETECTED:' in line_upper or 'VIOLENCE:' in line_upper:
                if 'YES' in line_upper:
                    is_violence = True
                    violence_text = "YES"
                else:
                    is_violence = False
                    violence_text = "NO"
            
            elif 'SEVERITY:' in line_upper or 'SEVERITY' in line_upper:
                try:
                    severity_score = int(''.join(filter(str.isdigit, line.split(':')[-1])))
                    severity_score = max(0, min(10, severity_score))
                except:
                    severity_score = 5 if is_violence else 0
            
            elif 'DESCRIPTION:' in line_upper:
                desc_start = line.find(':') + 1
                description = line[desc_start:].strip()
                
                for j in range(i + 1, len(lines)):
                    next_line = lines[j].strip()
                    if next_line and not any(marker in next_line.upper() for marker in ['VIOLENCE_DETECTED:', 'VIOLENCE:', 'SEVERITY:', 'DESCRIPTION:']):
                        description += " " + next_line
                    elif next_line and any(marker in next_line.upper() for marker in ['VIOLENCE_DETECTED:', 'VIOLENCE:', 'SEVERITY:', 'DESCRIPTION:']):
                        break
        
        # Fallback description if empty
        if not description.strip():
            if is_violence:
                description = f"Violence detected with severity level {severity_score}/10. Immediate intervention may be required."
            else:
                description = "No violence detected or false positive."
        
        try:
            genai.delete_file(video_file.name)
        except:
            pass
        
        return {
            'is_violence': is_violence,
            'VIOLENCE_DETECTED': violence_text,
            'SEVERITY': severity_score,
            'DESCRIPTION': description.strip(),
        }
    
    else:
        # Parse accident detection response
        is_accident = False
        accident_text = "NO"
        severity_score = 0
        description = ""
        
        lines = response_text.split('\n')
        for i, line in enumerate(lines):
            line_upper = line.upper()
            
            if 'ACCIDENT:' in line_upper:
                if 'YES' in line_upper:
                    is_accident = True
                    accident_text = "YES"
                else:
                    is_accident = False
                    accident_text = "NO"
            
            elif 'SEVERITY:' in line_upper or 'SEVERITY' in line_upper:
                try:
                    severity_score = int(''.join(filter(str.isdigit, line.split(':')[-1])))
                    severity_score = max(0, min(10, severity_score))
                except:
                    severity_score = 5 if is_accident else 0
            
            elif 'DESCRIPTION:' in line_upper:
                desc_start = line.find(':') + 1
                description = line[desc_start:].strip()
                
                for j in range(i + 1, len(lines)):
                    next_line = lines[j].strip()
                    if next_line and not any(marker in next_line.upper() for marker in ['ACCIDENT:', 'SEVERITY:', 'DESCRIPTION:']):
                        description += " " + next_line
                    elif next_line and any(marker in next_line.upper() for marker in ['ACCIDENT:', 'SEVERITY:', 'DESCRIPTION:']):
                        break
        
        # Fallback description if empty
        if not description.strip():
            if is_accident:
                description = f"Vehicle accident detected with severity level {severity_score}/10. Emergency response may be required."
            else:
                description = "No accident detected or false positive."
        
        try:
            genai.delete_file(video_file.name)
        except:
            pass
        
        return {
            'is_accident': is_accident,
            'ACCIDENT': accident_text,
            'SEVERITY': severity_score,
            'DESCRIPTION': description.strip(),
        }
