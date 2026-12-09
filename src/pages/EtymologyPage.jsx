import Layout from '../components/Layout';
import Etymology from '../components/Etymology';

export default function EtymologyPage() {
    return (
        <Layout>
            <main className="container py-5 flex-grow-1">
                <h1 className="mb-4">Etymology Tree Generator</h1>
                <Etymology />
                <p className="mb-4">
                    Type an English word to see where it came from. The tree starts with your word and branches down through its earlier forms. Not every word is covered, and some
                    histories may be incompletem these will be fixed in an update soon.
                </p>
                <p className="small mt-4">
                    Data from <a href="https://en.wiktionary.org">Wiktionary</a> via{' '}
                    <a href="https://kaikki.org">Kaikki</a> (CC BY-SA).
                </p>
            </main>
        </Layout>
    );
}