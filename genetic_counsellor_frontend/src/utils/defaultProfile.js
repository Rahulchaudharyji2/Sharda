// src/utils/defaultProfile.js
// PatientProfile के लिए डिफ़ॉल्ट मान
export const initialProfile = {
    age: 35,
    sex: 'female',
    height: 165,
    weight: 68,
    bmi: 0,
    lifestyle: {
      smoker: 'never',
      alcohol: 'rarely',
      exerciseFrequency: '1-2',
      diet: 'mixed',
      sleep: '6-8',
    },
    familyHistory: {
      diabetes: false, celiac: false, breastCancer: false, heartDisease: false,
      hypertension: false, alzheimers: false, colonCancer: false, prostateCancer: false,
      other: false, otherText: '',
    },
    clinical: {
      notes: '', bloodSugar: '', cholesterol: '', bpSystolic: '', bpDiastolic: '',
      clinicalTestFile: null,
    },
};