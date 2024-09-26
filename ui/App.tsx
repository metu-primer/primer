import * as React from 'react';
import { useState, useEffect } from 'react';
import { Button, Modal, Radio, Input } from 'antd';
import { RadioChangeEvent } from 'antd/es/radio';
import { SettingOutlined } from '@ant-design/icons';
import axios from "axios";
const LOCAL_STORAGE_KEY = 'savedUrls';
const path_to_backend = "http://127.0.0.1:5000";
function App() {
    const [query, setQuery] = useState('');
    const [modalVisible, setModalVisible] = useState(false);
    const [selectedIndex, setSelectedIndex] = useState<string | null>(null);
    const [url, setUrl] = useState('');
    const [savedUrls, setSavedUrls] = useState<string[]>([]);
    const [showSuggestions, setShowSuggestions] = useState(false);

    useEffect(() => {

        const savedUrlsFromStorage = localStorage.getItem(LOCAL_STORAGE_KEY);
        if (savedUrlsFromStorage) {
            setSavedUrls(JSON.parse(savedUrlsFromStorage));
        }
    }, []);

    const handleQueryChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        setQuery(e.target.value);
    };

    const handleSearch = async () => {
        console.log('Query:', query);
        console.log('Selected Index:', selectedIndex);
        console.log('URL:', url);

        if (!query || !selectedIndex || !url) {
            console.error("Please provide query, selected index, and URL");
            return;
        }


        if (url) {
            const newSavedUrls = [...savedUrls];
            if (!newSavedUrls.includes(url)) {
                newSavedUrls.unshift(url);
                if (newSavedUrls.length > 3) {
                    newSavedUrls.pop();
                }
                setSavedUrls(newSavedUrls);
                localStorage.setItem(LOCAL_STORAGE_KEY, JSON.stringify(newSavedUrls));
            }
        }


        const requestData = {
            "query": query,
            "selectedIndex": selectedIndex,
            "url":[url].concat(savedUrls.slice(0,2))
        };

        try {
            const response = await axios.post(`${path_to_backend}/predict`, requestData);
            console.log('Response:', response.data);
        } catch (error) {
            console.error('Error during the API call:', error);
        }
    };


    const showModal = () => {
        setModalVisible(true);
    };

    const handleModalOk = () => {
        setModalVisible(false);
    };

    const handleModalCancel = () => {
        setModalVisible(false);
    };

    const handleIndexChange = (e: RadioChangeEvent) => {
        setSelectedIndex(e.target.value);
    };

    const handleUrlChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        setUrl(e.target.value);
    };

    const handleFolderSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
        const files = e.target.files;
        if (files && files.length > 0) {
            const folderPath = files[0].webkitRelativePath.split('/')[0];
            setUrl(folderPath);
        }
    };

    const handleSuggestionClick = (suggestedUrl: string) => {
        setQuery(suggestedUrl);
        setShowSuggestions(false);
    };

    return (
        <div style={{ height: '100vh', display: 'flex', flexDirection: 'column' }}>
            <header style={{ display: 'flex', justifyContent: 'space-between', padding: '16px' }}>
                <h1 style={{ margin: 0 }}>Image Search with Text Prompt</h1>
                <Button
                    type="link"
                    icon={<SettingOutlined />}
                    onClick={showModal}
                    style={{ marginLeft: 'auto' }}
                >
                    Settings
                </Button>
            </header>

            <div
                style={{
                    display: 'flex',
                    justifyContent: 'center',
                    alignItems: 'center',
                    flexGrow: 1,
                    position: 'relative',
                }}
            >
                <div style={{ textAlign: 'center' }}>
                    <input
                        type="text"
                        value={query}
                        onChange={handleQueryChange}
                        onClick={() => setShowSuggestions(true)}
                        placeholder="Enter your search query"
                        style={{
                            width: '400px',
                            height: '40px',
                            fontSize: '16px',
                            padding: '8px',
                            borderRadius: '4px',
                            border: '1px solid #ccc',
                        }}
                    />
                    <div style={{ marginTop: '16px' }}>
                        <Button type="primary" onClick={handleSearch} style={{ width: '150px' }}>
                            Search
                        </Button>
                    </div>


                    {showSuggestions && savedUrls.length > 0 && (
                        <div
                            style={{
                                position: 'absolute',
                                top: '100%',
                                width: '400px',
                                border: '1px solid #ccc',
                                borderRadius: '4px',
                                background: '#fff',
                                zIndex: 1000,
                                maxHeight: '120px',
                                overflowY: 'auto',
                            }}
                        >
                            {savedUrls.map((savedUrl, index) => (
                                <div
                                    key={index}
                                    style={{
                                        padding: '8px',
                                        cursor: 'pointer',
                                        borderBottom: index < savedUrls.length - 1 ? '1px solid #ccc' : 'none',
                                    }}
                                    onClick={() => handleSuggestionClick(savedUrl)}
                                >
                                    {savedUrl}
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            </div>

            <Modal
                title="Settings"
                visible={modalVisible}
                onOk={handleModalOk}
                onCancel={handleModalCancel}
                okText="Confirm"
                cancelText="Cancel"
            >
                <div style={{border: '1px solid #ccc', padding: '10px', borderRadius: '8px', marginBottom: '16px'}}>
                    <h3>Select Index</h3>
                    <Radio.Group onChange={handleIndexChange} value={selectedIndex}>
                        <Radio value="IndexIVFPQ">IndexIVFPQ</Radio>
                        <Radio value="IndexFlatL2">IndexFlatL2</Radio>
                        <Radio value="IndexIVFFlat">IndexIVFFlat</Radio>
                    </Radio.Group>
                </div>


                <div style={{border: '1px solid #ccc', padding: '10px', borderRadius: '8px'}}>
                    <h3>URL Selection</h3>
                    <Input
                        placeholder="Enter URL"
                        value={url}
                        onChange={handleUrlChange}
                        style={{width: 'calc(100% - 180px)', marginRight: 8}}
                    />


                    <input
                        id="folderInput"
                        type="file"
                        {...({webkitdirectory: true} as React.InputHTMLAttributes<HTMLInputElement>)}
                        onChange={handleFolderSelect}
                        style={{display: 'none'}}
                    />


                    <Button
                        onClick={() => document.getElementById("folderInput")?.click()}
                        style={{width: '160px'}}
                    >
                        Select Folder
                    </Button>


                    {url && (
                        <div style={{marginTop: 16}}>
                            <strong>Selected Folder:</strong> {url}
                        </div>
                    )}
                </div>
            </Modal>
        </div>
    );
}

export default App;

