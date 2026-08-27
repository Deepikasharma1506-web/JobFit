import base64,json,os
class SarvamServiceError(Exception): pass
def client():
 key=os.getenv('SARVAM_API_KEY')
 if not key: raise SarvamServiceError('SARVAM_API_KEY is not configured')
 try:
  from sarvamai import SarvamAI
  return SarvamAI(api_subscription_key=key)
 except Exception as e: raise SarvamServiceError(str(e))
def _chat(messages):
 try:return client().chat.completions(model=os.getenv('SARVAM_CHAT_MODEL','sarvam-105b'),messages=messages,reasoning_effort=None).choices[0].message.content
 except Exception as e: raise SarvamServiceError(str(e))
def career_advice_with_sarvam(profile,jobs,question,language):
 system='You are JobFit AI Career Assistant. Use ONLY supplied profile and deterministic results. Never invent requirements or override eligibility. Reply in '+language+'.'
 return _chat([{'role':'system','content':system},{'role':'user','content':json.dumps({'profile':profile,'recommended_jobs':jobs,'question':question})}])
def explain_eligibility_with_sarvam(context,language):return _chat([{'role':'system','content':'You explain JobFit eligibility using ONLY provided structured data. Never invent requirements or override its result. Reply in '+language+'.'},{'role':'user','content':json.dumps(context,default=str)}])
def translate_with_sarvam(text,source='en-IN',target='hi-IN'):
 if not isinstance(text,str) or not text.strip():raise SarvamServiceError('A job description is required for translation')
 # Sarvam's modern-colloquial mode produces natural, student-facing Hindi while
 # preserving commonly used technical English terms better than literal/formal output.
 try:return client().text.translate(input=text.strip(),source_language_code=source,target_language_code=target,mode='modern-colloquial',model='mayura:v1',output_script='fully-native').translated_text
 except Exception as e:raise SarvamServiceError(str(e))
def speech_to_text_with_sarvam(stream,filename,mode='codemix'):
 try:return client().speech_to_text.transcribe(file=stream,model=os.getenv('SARVAM_STT_MODEL','saaras:v3'),mode=mode).transcript
 except Exception as e:raise SarvamServiceError(str(e))
def text_to_speech_with_sarvam(text,language='en-IN'):
 try:return client().text_to_speech.convert(text=text,language_code=language,model=os.getenv('SARVAM_TTS_MODEL','bulbul:v3')).audios[0]
 except Exception as e:raise SarvamServiceError(str(e))
def health_check():
 if not os.getenv('SARVAM_API_KEY'):return 'Not Configured'
 try:_chat([{'role':'user','content':'Reply OK'}]);return 'Connected'
 except SarvamServiceError:return 'Unavailable'
